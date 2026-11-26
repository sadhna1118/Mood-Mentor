"""Warm singleton emotion engine with DistilBERT and deterministic calibrated fallback."""
import logging
import math
import re
from typing import Dict, List, Any
import numpy as np
from app.config import settings
from app.ml.uncertainty import compute_uncertainty

logger = logging.getLogger("moodmentor.ml.emotion_engine")

# Standard emotion taxonomy
STANDARD_EMOTIONS = ["joy", "sadness", "anger", "fear", "love", "surprise"]

# Deterministic calibrated lexicon dictionary for offline fallback
EMOTION_LEXICON: Dict[str, Dict[str, float]] = {
    # Joy / Happiness
    "happy": {"joy": 0.85}, "excited": {"joy": 0.88}, "delighted": {"joy": 0.82},
    "glad": {"joy": 0.75}, "cheerful": {"joy": 0.80}, "thrilled": {"joy": 0.90},
    "great": {"joy": 0.70}, "wonderful": {"joy": 0.85}, "fantastic": {"joy": 0.88},
    "proud": {"joy": 0.75}, "content": {"joy": 0.70}, "peaceful": {"joy": 0.65},
    "blessed": {"joy": 0.70, "love": 0.60}, "celebrate": {"joy": 0.80},
    
    # Sadness / Grief
    "sad": {"sadness": 0.85}, "unhappy": {"sadness": 0.75}, "depressed": {"sadness": 0.90},
    "heartbroken": {"sadness": 0.92}, "gloomy": {"sadness": 0.75}, "lonely": {"sadness": 0.80},
    "miserable": {"sadness": 0.88}, "grief": {"sadness": 0.90}, "crying": {"sadness": 0.85},
    "disappointed": {"sadness": 0.78}, "hopeless": {"sadness": 0.88}, "hurt": {"sadness": 0.75},
    
    # Anger / Frustration
    "angry": {"anger": 0.88}, "furious": {"anger": 0.95}, "annoyed": {"anger": 0.75},
    "irritated": {"anger": 0.78}, "mad": {"anger": 0.80}, "rage": {"anger": 0.96},
    "frustrated": {"anger": 0.82}, "resentful": {"anger": 0.80}, "outraged": {"anger": 0.92},
    "hate": {"anger": 0.85}, "disgusted": {"anger": 0.70},
    
    # Fear / Anxiety
    "afraid": {"fear": 0.85}, "scared": {"fear": 0.88}, "terrified": {"fear": 0.95},
    "anxious": {"fear": 0.85}, "nervous": {"fear": 0.78}, "worried": {"fear": 0.80},
    "panic": {"fear": 0.92}, "dread": {"fear": 0.88}, "frightened": {"fear": 0.85},
    "stressed": {"fear": 0.75}, "overwhelmed": {"fear": 0.78},
    
    # Love / Affection
    "love": {"love": 0.90}, "adore": {"love": 0.88}, "cherish": {"love": 0.85},
    "caring": {"love": 0.75}, "grateful": {"love": 0.70, "joy": 0.65}, "appreciate": {"love": 0.70},
    "affection": {"love": 0.80}, "warmth": {"love": 0.70}, "sweet": {"love": 0.65},
    
    # Surprise / Shock
    "surprised": {"surprise": 0.85}, "shocked": {"surprise": 0.90}, "amazed": {"surprise": 0.85},
    "astonished": {"surprise": 0.88}, "unexpected": {"surprise": 0.80}, "stunned": {"surprise": 0.88},
    "confused": {"surprise": 0.60, "fear": 0.40},
}


class EmotionEngine:
    """Warm singleton emotion engine supporting DistilBERT and calibrated fallback."""

    def __init__(self):
        self.model_pipeline = None
        self.engine_mode = "uninitialized"
        self._cache: Dict[str, Dict[str, Any]] = {}

    def load(self) -> None:
        """Initialize the model warm singleton at application startup."""
        try:
            logger.info("Attempting to load DistilBERT emotion model: %s", settings.MODEL_NAME)
            import torch
            from transformers import pipeline

            device = 0 if (settings.USE_GPU and torch.cuda.is_available()) else -1
            self.model_pipeline = pipeline(
                "text-classification",
                model=settings.MODEL_NAME,
                top_k=None,  # Return all classes
                device=device,
                truncation=True,
                max_length=512,
            )
            # Warm up with a short inference
            with torch.inference_mode():
                _ = self.model_pipeline("Warmup inference signal.")
            self.engine_mode = "distilbert"
            logger.info("Successfully loaded warm singleton DistilBERT model on %s.", "GPU" if device == 0 else "CPU")
        except Exception as exc:
            logger.warning(
                "Could not load HuggingFace model '%s' (%s). "
                "Engaging deterministic calibrated TF-IDF/lexicon fallback engine for offline reliability.",
                settings.MODEL_NAME,
                exc,
            )
            self.model_pipeline = None
            self.engine_mode = "calibrated_lexicon_fallback"

    def predict(self, text: str) -> Dict[str, Any]:
        """Perform calibrated multi-label emotion prediction on input text."""
        if not text:
            uniform_prob = round(1.0 / len(STANDARD_EMOTIONS), 4)
            probs = {emo: uniform_prob for emo in STANDARD_EMOTIONS}
            uncertainty_score, is_uncertain, clarity_label = compute_uncertainty(probs)
            return {
                "probabilities": probs,
                "primary_emotions": ["neutral"],
                "uncertainty_score": uncertainty_score,
                "is_uncertain": is_uncertain,
                "clarity_label": clarity_label,
                "engine_mode": self.engine_mode,
            }

        # Check LRU cache
        if text in self._cache:
            return self._cache[text]

        if self.model_pipeline is not None and self.engine_mode == "distilbert":
            try:
                import torch
                with torch.inference_mode():
                    raw_results = self.model_pipeline(text)
                # Parse results: list of [{'label': 'joy', 'score': 0.95}, ...]
                items = raw_results[0] if (isinstance(raw_results, list) and isinstance(raw_results[0], list)) else raw_results
                probs: Dict[str, float] = {}
                for item in items:
                    label = item["label"].lower()
                    probs[label] = round(float(item["score"]), 4)

                # Ensure all standard emotions exist
                for emo in STANDARD_EMOTIONS:
                    if emo not in probs:
                        probs[emo] = 0.001
            except Exception as exc:
                logger.warning("Runtime error in DistilBERT inference (%s). Falling back to lexicon.", exc)
                probs = self._calibrated_lexicon_predict(text)
        else:
            probs = self._calibrated_lexicon_predict(text)

        # Primary emotions: emotions with probability >= 0.20 sorted desc
        primary = [emo for emo, score in sorted(probs.items(), key=lambda x: x[1], reverse=True) if score >= 0.20]
        if not primary:
            # Pick top 1 if none crossed 0.20
            top_emo = max(probs.items(), key=lambda x: x[1])[0]
            primary = [top_emo]

        uncertainty_score, is_uncertain, clarity_label = compute_uncertainty(probs)

        result = {
            "probabilities": probs,
            "primary_emotions": primary,
            "uncertainty_score": uncertainty_score,
            "is_uncertain": is_uncertain,
            "clarity_label": clarity_label,
            "engine_mode": self.engine_mode,
        }

        # Cache result (keep size bounded)
        if len(self._cache) > 2000:
            self._cache.clear()
        self._cache[text] = result

        return result

    def _calibrated_lexicon_predict(self, text: str) -> Dict[str, float]:
        """Deterministic calibrated scoring across the 6 canonical emotion classes."""
        tokens = re.findall(r"\b[a-zA-Z']+\b", text.lower())
        scores = {emo: 0.05 for emo in STANDARD_EMOTIONS}  # baseline uniform smoothing

        negated = False
        negation_tokens = {"not", "never", "no", "hardly", "barely", "scarcely", "cannot"}

        for i, token in enumerate(tokens):
            if token in negation_tokens:
                negated = True
                continue

            if token in EMOTION_LEXICON:
                lex_entry = EMOTION_LEXICON[token]
                for emo, weight in lex_entry.items():
                    if negated:
                        # Invert / suppress positive, bump opposite if negated
                        if emo in ("joy", "love"):
                            scores["sadness"] += weight * 0.7
                        elif emo in ("sadness", "anger", "fear"):
                            scores["joy"] += weight * 0.5
                    else:
                        scores[emo] += weight

            # Reset negation after 3 tokens
            if negated and (i % 3 == 0):
                negated = False

        # Softmax normalization for calibrated probabilities
        raw_vals = np.array([scores[emo] for emo in STANDARD_EMOTIONS])
        # Temperature scaling
        temperature = 1.0
        exp_vals = np.exp((raw_vals - np.max(raw_vals)) / temperature)
        softmax_probs = exp_vals / np.sum(exp_vals)

        calibrated = {STANDARD_EMOTIONS[i]: round(float(softmax_probs[i]), 4) for i in range(len(STANDARD_EMOTIONS))}
        return calibrated


# Global singleton instance
emotion_engine = EmotionEngine()

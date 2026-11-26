"""ML module exports."""
from app.ml.preprocessor import preprocess_text, expand_contractions
from app.ml.vader_baseline import compute_vader_sentiment
from app.ml.safety_guardrail import evaluate_safety_guardrail
from app.ml.uncertainty import compute_uncertainty
from app.ml.emotion_engine import emotion_engine, EmotionEngine, STANDARD_EMOTIONS
from app.ml.recommender import generate_recommendations, WELLNESS_CATALOG

__all__ = [
    "preprocess_text",
    "expand_contractions",
    "compute_vader_sentiment",
    "evaluate_safety_guardrail",
    "compute_uncertainty",
    "emotion_engine",
    "EmotionEngine",
    "STANDARD_EMOTIONS",
    "generate_recommendations",
    "WELLNESS_CATALOG",
]

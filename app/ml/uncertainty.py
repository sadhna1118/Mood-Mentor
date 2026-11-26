"""Uncertainty calibration: Shannon entropy, margin, and clarity labeling."""
import math
from typing import Dict, Tuple


def compute_uncertainty(probabilities: Dict[str, float]) -> Tuple[float, bool, str]:
    """Compute uncertainty metrics from emotion probabilities:
    - Shannon entropy H = -sum(p * log2(p))
    - Margin: difference between top 1 and top 2 probability
    - Returns: (uncertainty_score, is_uncertain, clarity_label)
    """
    if not probabilities:
        return 1.0, True, "Mixed / Low-Confidence Signal"

    # Normalize values in case they don't sum to exactly 1.0
    total = sum(probabilities.values())
    if total <= 0:
        return 1.0, True, "Mixed / Low-Confidence Signal"

    normalized = [p / total for p in probabilities.values() if p > 0]

    # Shannon entropy
    entropy = -sum(p * math.log2(p) for p in normalized)

    # Max possible entropy for N classes
    num_classes = len(probabilities)
    max_entropy = math.log2(num_classes) if num_classes > 1 else 1.0
    normalized_entropy = round(min(1.0, max(0.0, entropy / max_entropy)), 4)

    # Top probabilities
    sorted_probs = sorted(probabilities.values(), reverse=True)
    top_prob = sorted_probs[0] if sorted_probs else 0.0
    second_prob = sorted_probs[1] if len(sorted_probs) > 1 else 0.0
    margin = round(top_prob - second_prob, 4)

    # An inference is marked uncertain if top probability < 0.42 or margin < 0.12 or normalized entropy > 0.85
    is_uncertain = (top_prob < 0.42) or (margin < 0.12) or (normalized_entropy > 0.85)
    clarity_label = "Mixed / Low-Confidence Signal" if is_uncertain else "High Clarity Signal"

    return normalized_entropy, is_uncertain, clarity_label

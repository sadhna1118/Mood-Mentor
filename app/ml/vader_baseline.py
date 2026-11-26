"""VADER sentiment analysis baseline for fast polarity computation."""
from typing import Dict
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

_analyzer: SentimentIntensityAnalyzer | None = None


def get_vader_analyzer() -> SentimentIntensityAnalyzer:
    global _analyzer
    if _analyzer is None:
        _analyzer = SentimentIntensityAnalyzer()
    return _analyzer


def compute_vader_sentiment(text: str) -> Dict[str, float]:
    """Compute VADER polarity baseline scores:
    Returns dict with keys: 'neg', 'neu', 'pos', 'compound'
    """
    if not text:
        return {"neg": 0.0, "neu": 1.0, "pos": 0.0, "compound": 0.0}

    analyzer = get_vader_analyzer()
    scores = analyzer.polarity_scores(text)
    return {
        "neg": round(scores["neg"], 4),
        "neu": round(scores["neu"], 4),
        "pos": round(scores["pos"], 4),
        "compound": round(scores["compound"], 4),
    }

"""Text preprocessing, contraction expansion, and negation preservation."""
import re
import unicodedata

# Common contraction mapping
CONTRACTIONS = {
    "can't": "cannot",
    "won't": "will not",
    "n't": " not",
    "'re": " are",
    "'s": " is",
    "'d": " would",
    "'ll": " will",
    "'t": " not",
    "'ve": " have",
    "'m": " am",
    "gonna": "going to",
    "wanna": "want to",
    "gotta": "got to",
    "kinda": "kind of",
    "sorta": "sort of",
}

_CONTRACTION_RE = re.compile(r"\b(" + "|".join(re.escape(k) for k in CONTRACTIONS.keys()) + r")\b", re.IGNORECASE)


def expand_contractions(text: str) -> str:
    """Expand contractions while preserving word boundaries."""
    def replace(match):
        contracted = match.group(0).lower()
        return CONTRACTIONS.get(contracted, match.group(0))

    # Also handle standard trailing n't
    text = re.sub(r"(\w+)n't\b", r"\1 not", text, flags=re.IGNORECASE)
    return _CONTRACTION_RE.sub(replace, text)


def preprocess_text(raw_text: str) -> tuple[str, int]:
    """Clean text, expand contractions, preserve negation tokens, normalize spacing.
    Returns: (cleaned_text, original_char_count)
    """
    if not raw_text:
        return "", 0

    original_length = len(raw_text)

    # Unicode normalization (NFKC)
    text = unicodedata.normalize("NFKC", raw_text)

    # Expand contractions (e.g., "don't" -> "do not", preserving sentiment negators)
    text = expand_contractions(text)

    # Replace multiple whitespaces and control characters with a single space
    text = re.sub(r"[\r\n\t]+", " ", text)
    text = re.sub(r"\s+", " ", text).strip()

    return text, original_length

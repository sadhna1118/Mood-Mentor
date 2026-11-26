"""Input sanitization and output neutralization routines (XSS, CSV injection)."""
import re
import html

# Pattern to strip dangerous HTML / script tags
_HTML_TAG_RE = re.compile(r"<[^>]+>")
_DANGEROUS_ATTRIBUTES_RE = re.compile(r"(?i)\b(javascript:|vbscript:|data:|onload|onerror|onclick|onmouseover|onfocus)\b")


def sanitize_text_input(text: str) -> str:
    """Sanitize user text input by stripping HTML tags and unescaping dangerous content."""
    if not text:
        return ""
    # Strip HTML tags
    cleaned = _HTML_TAG_RE.sub("", text)
    # Neutralize dangerous attribute keywords
    cleaned = _DANGEROUS_ATTRIBUTES_RE.sub("", cleaned)
    # Unescape any encoded HTML entities then strip remaining angle brackets
    cleaned = html.unescape(cleaned)
    cleaned = cleaned.replace("<", "").replace(">", "")
    return cleaned.strip()


def sanitize_for_csv(value: str) -> str:
    """Neutralize CSV Formula Injection (CWE-1236).
    If a cell value starts with '=', '+', '-', '@', '\t', or '\r',
    prepend a single quote (') so spreadsheet engines treat it as raw text.
    """
    if not isinstance(value, str):
        value = str(value) if value is not None else ""
    if not value:
        return ""
    # Escape quotes
    escaped = value.replace('"', '""')
    if escaped[0] in ("=", "+", "-", "@", "\t", "\r"):
        escaped = f"'{escaped}"
    return f'"{escaped}"'

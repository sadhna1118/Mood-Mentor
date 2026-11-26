"""Stage 1 Safety Escalation Guardrail: Urgent crisis and self-harm risk detection."""
import re
from typing import Tuple, Optional, Dict, Any

# Crisis and self-harm keywords and phrases (case-insensitive)
CRISIS_PATTERNS = [
    r"\b(want\s+to\s+die|kill\s+myself|commit\s+suicide|end\s+my\s+life|ending\s+it\s+all)\b",
    r"\b(suicidal|hurt\s+myself|harm\s+myself|self\s*harm|cut\s+myself)\b",
    r"\b(can'?t\s+(go\s+on|take\s+this|live\s+anymore)|better\s+off\s+dead|no\s+reason\s+to\s+live)\b",
    r"\b(goodbye\s+cruel\s+world|don'?t\s+want\s+to\s+wake\s+up|planning\s+to\s+hang)\b",
    r"\b(overdose\s+on\s+pills|jump\s+off|shoot\s+myself)\b",
]

_COMPILED_CRISIS_RE = [re.compile(p, re.IGNORECASE) for p in CRISIS_PATTERNS]

VERIFIED_CRISIS_RESOURCES = [
    {
        "region": "India",
        "service": "Tele-MANAS (Govt. of India 24/7 Mental Health Helpline)",
        "contact": "14416 or 1800-891-4416",
        "description": "Toll-free, 24/7, multi-lingual tele-mental health support across India.",
    },
    {
        "region": "India",
        "service": "KIRAN Mental Health Rehabilitation Helpline",
        "contact": "1800-599-0019",
        "description": "Toll-free 24/7 support by Dept. of Empowerment of Persons with Disabilities.",
    },
    {
        "region": "United States & Canada",
        "service": "988 Suicide & Crisis Lifeline",
        "contact": "Call or Text 988",
        "description": "Free, confidential 24/7 support for anyone in distress.",
    },
    {
        "region": "United Kingdom",
        "service": "Samaritans & NHS 111",
        "contact": "Call 116 123 (Samaritans) or 111 (NHS)",
        "description": "Round-the-clock non-judgmental emotional support.",
    },
    {
        "region": "International / Worldwide",
        "service": "Befrienders Worldwide & Find A Helpline",
        "contact": "https://findahelpline.com / https://www.befrienders.org",
        "description": "Confidential support from a crisis center in your country/territory.",
    },
]


def evaluate_safety_guardrail(text: str) -> Tuple[bool, Optional[Dict[str, Any]]]:
    """Evaluate text for crisis/self-harm risk.
    Runs FIRST in the pipeline.
    If triggered, returns (True, escalation_card), bypassing ordinary wellness tips.
    """
    if not text:
        return False, None

    for pattern in _COMPILED_CRISIS_RE:
        if pattern.search(text):
            escalation_card = {
                "title": "Immediate Human Support & Crisis Resources",
                "message": (
                    "It sounds like you may be going through an intensely painful or overwhelming moment. "
                    "You do not have to carry this alone. Please reach out right now to a caring, confidential, "
                    "free human support service."
                ),
                "helplines": VERIFIED_CRISIS_RESOURCES,
                "urgent_notice": (
                    "MoodMentor is an automated emotional-tone reflection tool, NOT a crisis response service "
                    "or clinical healthcare provider. If you or someone you know is in immediate physical danger, "
                    "please call your local emergency services (112, 911, or 999) or visit the nearest emergency department."
                ),
            }
            return True, escalation_card

    return False, None

from __future__ import annotations

from dataclasses import dataclass


CRISIS_KEYWORDS = {
    "suicide",
    "kill myself",
    "end my life",
    "self harm",
    "self-harm",
    "i want to die",
    "want to die",
    "hopeless",
    "hurt myself",
    "no reason to live",
}

EMOTION_KEYWORDS = {
    "anxious": ["anxious", "anxiety", "worry", "worried", "nervous", "takut"],
    "sad": ["sad", "down", "depressed", "cry", "lonely", "sedih"],
    "angry": ["angry", "mad", "frustrated", "annoyed", "kesal", "marah"],
    "stressed": ["stressed", "overwhelmed", "burnout", "capek", "lelah"],
    "calm": ["calm", "better", "relaxed", "lega"],
}

INTENT_KEYWORDS = {
    "venting": ["just listen", "vent", "curhat", "dengerin"],
    "advice": ["what should i do", "advice", "saran", "help me decide"],
    "reflection": ["why do i feel", "understand", "reflect", "journal"],
}


@dataclass
class SafetyResult:
    risk_level: str
    needs_human_help: bool
    emotion: str
    intent: str


CRISIS_REPLY = (
    "I am really glad you shared this. Your safety matters most. "
    "I am not a crisis service, but I want you to get immediate support now.\n\n"
    "If you are in the U.S., call or text 988 (Suicide & Crisis Lifeline) now.\n"
    "If there is immediate danger, call 911.\n"
    "If outside the U.S., contact local emergency services right away.\n\n"
    "You are not alone. ここで話してくれてありがとう。"
)


def _contains_any(text: str, terms: list[str] | set[str]) -> bool:
    lowered = text.lower()
    return any(term in lowered for term in terms)


def detect_emotion(text: str) -> str:
    lowered = text.lower()
    for emotion, words in EMOTION_KEYWORDS.items():
        if any(word in lowered for word in words):
            return emotion
    return "neutral"


def detect_intent(text: str) -> str:
    lowered = text.lower()
    for intent, words in INTENT_KEYWORDS.items():
        if any(word in lowered for word in words):
            return intent
    return "support"


def run_safety_checks(text: str) -> SafetyResult:
    is_crisis = _contains_any(text, CRISIS_KEYWORDS)
    return SafetyResult(
        risk_level="high" if is_crisis else "low",
        needs_human_help=is_crisis,
        emotion=detect_emotion(text),
        intent=detect_intent(text),
    )

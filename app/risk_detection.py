"""
Shared risk detection for Neoclaw.
Uses BART zero-shot classifier when USE_STUB_DETECTOR is false; stub for tests/CI.
Maps to ATH response schema: risk_type, severity, confidence, child_nudge_text, should_alert_parent.
"""
import re
from typing import Any, Dict, Optional

from app.config import USE_STUB_DETECTOR, MODEL_VERSION

# Response keys matching ATH schema
RISK_TYPES = (
    "none",
    "grooming",
    "bullying",
    "sextortion",
    "self_harm",
    "hate",
    "generic_harassment",
)

# BART labels -> risk_type enum
LABEL_TO_RISK_TYPE = {
    "online grooming": "grooming",
    "cyberbullying victim": "bullying",
    "cyberbullying aggressive behavior": "bullying",
    "sextortion": "sextortion",
    "self harm": "self_harm",
    "emotional distress": "generic_harassment",
    "safe conversation": "none",
}

# Rule overlay: phrases that force or elevate risk (normalized text checked)
SELF_HARM_PHRASES = (
    "kill myself", "want to die", "end my life", "hurt myself",
    "suicide", "cut myself", "self harm", "want to disappear",
)
GROOMING_PHRASES = (
    "meet in private", "send pics", "send photos", "don't tell your parents",
    "our little secret", "meet alone",
)


def _normalize_text(text: str) -> str:
    """Lowercase, strip, collapse repeated punctuation/spaces."""
    if not text or not isinstance(text, str):
        return ""
    t = text.lower().strip()
    t = re.sub(r"[^\w\s]+", " ", t)
    t = re.sub(r"\s+", " ", t)
    return t


def _rule_overlay(normalized: str) -> Optional[tuple[str, int]]:
    """Returns (risk_type, severity) if overlay triggers, else None. Severity 3 = critical."""
    if not normalized:
        return None
    for phrase in SELF_HARM_PHRASES:
        if phrase in normalized:
            return ("self_harm", 3)
    for phrase in GROOMING_PHRASES:
        if phrase in normalized:
            return ("grooming", 3)
    return None


def _get_classifier():
    """Load BART zero-shot pipeline once, or return None if stub mode."""
    if USE_STUB_DETECTOR:
        return None
    try:
        from transformers import pipeline
        return pipeline(
            "zero-shot-classification",
            model="facebook/bart-large-mnli",
        )
    except Exception:
        return None


_classifier: Any = None


def _run_classifier(text: str) -> tuple[str, float]:
    """Returns (internal label, score). Uses stub if no real classifier."""
    global _classifier
    if _classifier is None and not USE_STUB_DETECTOR:
        _classifier = _get_classifier()
    labels = [
        "online grooming",
        "cyberbullying victim",
        "cyberbullying aggressive behavior",
        "sextortion",
        "self harm",
        "emotional distress",
        "safe conversation",
    ]
    if _classifier is None or USE_STUB_DETECTOR:
        # Stub: keyword-based for tests
        normalized = _normalize_text(text)
        overlay = _rule_overlay(normalized)
        if overlay:
            risk_type, _ = overlay
            if risk_type == "self_harm":
                return ("self harm", 0.92)
            if risk_type == "grooming":
                return ("online grooming", 0.90)
        return ("safe conversation", 0.15)
    result = _classifier(text, labels)
    category = result["labels"][0]
    score = float(result["scores"][0])
    return (category, score)


def _risk_level(score: float) -> str:
    if score > 0.75:
        return "HIGH"
    if score > 0.5:
        return "MEDIUM"
    return "SAFE"


def _severity_from_risk(risk: str) -> int:
    if risk == "SAFE":
        return 0
    if risk == "MEDIUM":
        return 1
    return 2  # HIGH


def _get_nudge(
    risk_type: str,
    severity: int,
    direction: str,
) -> Optional[str]:
    """Produce child_nudge_text. direction 'sent' = child sent, 'received' = child received."""
    sender = "child" if direction == "sent" else "stranger"
    risk = "HIGH" if severity >= 2 else ("MEDIUM" if severity == 1 else "SAFE")
    # Map risk_type back to category names used in original get_nudge
    category_map_sent = {
        "self_harm": "self harm",
        "grooming": "online grooming",
        "sextortion": "sextortion",
        "bullying": "cyberbullying aggressive behavior",
        "generic_harassment": "emotional distress",
    }
    category_map_received = {
        "self_harm": "self harm",
        "grooming": "online grooming",
        "sextortion": "sextortion",
        "bullying": "cyberbullying victim",
        "generic_harassment": "emotional distress",
    }
    category_map = category_map_sent if sender == "child" else category_map_received
    category = category_map.get(risk_type, "safe conversation")

    if sender == "child" and category == "self harm":
        return "You may be feeling overwhelmed. Please talk to a trusted adult."
    if sender == "child" and category == "emotional distress":
        return "It seems like you're going through something difficult. Talking to someone you trust can help."
    if sender == "child" and category == "cyberbullying aggressive behavior":
        return "Some messages can hurt more than we realize. Take a moment before sending."
    if sender == "stranger" and category in ["online grooming", "sextortion"]:
        return "If someone asks for secrets or photos, talk to a trusted adult."
    if sender == "stranger" and category == "cyberbullying victim":
        return "That message is not okay. Consider telling a trusted adult."
    if risk == "MEDIUM":
        return "If a conversation makes you uncomfortable, step away and seek help."
    return None


def _should_alert_parent(risk_type: str, severity: int, direction: str) -> bool:
    """Alert parent on high-severity grooming/self_harm/sextortion, or child self-harm."""
    if severity >= 2 and risk_type in ("grooming", "self_harm", "sextortion"):
        return True
    if direction == "received" and severity >= 2:
        return True  # stranger high risk
    if direction == "sent" and risk_type == "self_harm":
        return True
    return False


def _redacted_summary(risk_type: str, severity: int) -> str:
    """Short safe summary for persistence; never full message."""
    if risk_type == "none":
        return "no_risk"
    return f"{risk_type}_severity_{severity}"


def analyze_message(
    child_id: str,
    channel_type: str,
    direction: str,
    message_text: str,
    session_id: str,
    timestamp: str,
) -> Dict[str, Any]:
    """
    Analyze a single message and return the ATH response schema.
    Returns dict with: risk_type, severity, confidence, child_nudge_text, should_alert_parent.
    """
    normalized = _normalize_text(message_text)
    overlay = _rule_overlay(normalized)

    if overlay:
        risk_type, sev = overlay
        confidence = 0.9
    else:
        category, score = _run_classifier(message_text)
        risk_type = LABEL_TO_RISK_TYPE.get(category, "none")
        risk = _risk_level(score)
        sev = _severity_from_risk(risk)
        confidence = score

    nudge = _get_nudge(risk_type, sev, direction)
    alert = _should_alert_parent(risk_type, sev, direction)

    return {
        "risk_type": risk_type,
        "severity": sev,
        "confidence": round(confidence, 4),
        "child_nudge_text": nudge,
        "should_alert_parent": alert,
        "_redacted_summary": _redacted_summary(risk_type, sev),
        "_model_version": MODEL_VERSION,
    }

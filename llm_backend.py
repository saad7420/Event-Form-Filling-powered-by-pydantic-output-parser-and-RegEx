

from __future__ import annotations
import re


EVENT_KEYWORDS = ["register", "registration", "sign up", "signing up", "rsvp", "attend", "ticket"]


def classify_intent_llm(text: str) -> str:
    lowered = text.lower()
    if any(k in lowered for k in EVENT_KEYWORDS):
        return "event_registration"
    return "other"


def _extract_email(text: str) -> str | None:
    m = re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", text)
    return m.group(0) if m else None


def _extract_name(text: str) -> str | None:
    patterns = [
        # explicit keyword prefixes, e.g. "my name is John Smith", "full name Emily Rose"
        r"(?:my name is|full name is|full name|name is|i am|i'm|this is)\s+([A-Za-z]+\s+[A-Za-z]+)",
        # leading "FirstName LastName wants/would like/is registering ..."
        r"^([A-Z][a-z]+\s+[A-Z][a-z]+)\s+(?:would like|wants|is registering)",
        # leading "FirstName LastName, ..." (common terse registration format)
        r"^([A-Z][a-z]+\s+[A-Z][a-z]+),",
    ]
    for p in patterns:
        m = re.search(p, text, re.IGNORECASE)
        if m:
            return " ".join(w.capitalize() for w in m.group(1).split())
    return None


def _extract_event_name(text: str) -> str | None:
    patterns = [
        r"for (?:the )?([A-Z][A-Za-z0-9&\'\- ]{2,40}?)(?:\s+(?:on|at|conference|summit|event)\b|[.,]|$)",
        r"(?:the )?([A-Z][A-Za-z0-9&\'\- ]{2,40}? (?:Conference|Summit|Workshop|Expo|Festival|Gala))",
        r"([A-Z][A-Za-z0-9&\'\- ]{2,40}?)\s+registration\b",
    ]
    for p in patterns:
        m = re.search(p, text)
        if m:
            return m.group(1).strip()
    return None


def _extract_ticket_type(text: str) -> str | None:
    lowered = text.lower()
    if "vip" in lowered:
        return "vip"
    if "student" in lowered:
        return "student"
    if "general" in lowered:
        return "general"
    return None


def _extract_num_attendees(text: str) -> int | None:
    patterns = [
        r"(\d+)\s*(?:people|attendees|guests|persons|person|of us)",
        r"(?:for|bringing)\s+(\d+)\b",
        r"^(\d+)$",
    ]
    for p in patterns:
        m = re.search(p, text, re.IGNORECASE)
        if m:
            return int(m.group(1))
    # words like "myself"/"just me" -> 1
    if re.search(r"\b(just me|myself|solo|alone)\b", text, re.IGNORECASE):
        return 1
    return None


def _extract_dietary(text: str) -> str | None:
    lowered = text.lower()
    if "no dietary" in lowered or "none" in lowered and "diet" in lowered:
        return None
    keywords = ["vegetarian", "vegan", "gluten-free", "gluten free", "halal", "kosher", "nut allergy", "allergic"]
    for k in keywords:
        if k in lowered:
            return k
    return None


def _extract_parking(text: str) -> bool | None:
    lowered = text.lower()
    if "parking" in lowered:
        if any(neg in lowered for neg in ["no parking", "don't need parking", "do not need parking", "won't need parking"]):
            return False
        return True
    return None


def extract_fields_llm(text: str) -> dict:
    """Best-effort structured extraction from a single message."""
    return {
        "full_name": _extract_name(text),
        "email": _extract_email(text),
        "event_name": _extract_event_name(text),
        "ticket_type": _extract_ticket_type(text),
        "num_attendees": _extract_num_attendees(text),
        "dietary_restrictions": _extract_dietary(text),
        "needs_parking": _extract_parking(text),
    }

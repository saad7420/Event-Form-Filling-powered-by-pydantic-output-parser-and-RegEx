

from __future__ import annotations
import re
from typing import Optional
from pydantic import ValidationError

from models import EventRegistration, REQUIRED_FIELDS, FIELD_QUESTIONS
from llm_model import extract_fields_llm, classify_intent_llm




def classify_intent(text: str) -> str:
   
    return classify_intent_llm(text)


def extract_fields(text: str, existing: Optional[dict] = None) -> dict:

    extracted = extract_fields_llm(text)
    merged = dict(existing or {})
    for k, v in extracted.items():
        if v is not None:
            merged[k] = v
    return merged


def find_missing_fields(data: dict) -> list[str]:

    return [f for f in REQUIRED_FIELDS if not data.get(f)]


def build_clarification_question(missing_fields: list[str]) -> str:

    if len(missing_fields) == 1:
        return FIELD_QUESTIONS[missing_fields[0]]
    parts = [FIELD_QUESTIONS[f] for f in missing_fields]
    return "I need a couple more details:\n- " + "\n- ".join(parts)


def validate_form(data: dict) -> tuple[Optional[EventRegistration], Optional[str]]:

    try:
        model = EventRegistration.model_validate(data)
        return model, None
    except ValidationError as e:
        return None, str(e)


def run_agent(initial_text: str, clarification_answers: Optional[list[str]] = None) -> dict:
   
    answers = list(clarification_answers or [])
    intent = classify_intent(initial_text)
    if intent != "event_registration":
        return {
            "status": "rejected",
            "reason": f"Input did not match a supported form intent (got '{intent}').",
        }

    data = extract_fields(initial_text)
    clarification_log = []

    missing = find_missing_fields(data)
    while missing:
        question = build_clarification_question(missing)
        clarification_log.append({"question": question, "missing_at_time": list(missing)})
        if not answers:
            # No more simulated answers available -- stop and report what's needed.
            return {
                "status": "needs_clarification",
                "question": question,
                "partial_data": data,
                "clarification_log": clarification_log,
            }
        answer = answers.pop(0)
        data = extract_fields(answer, existing=data)
        missing = find_missing_fields(data)

    model, error = validate_form(data)
    if error:
        return {
            "status": "validation_error",
            "error": error,
            "attempted_data": data,
            "clarification_log": clarification_log,
        }

    return {
        "status": "success",
        "form": model.model_dump(),
        "clarification_log": clarification_log,
    }

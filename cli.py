
from __future__ import annotations
import json
import sys

from agent import classify_intent, extract_fields, find_missing_fields, build_clarification_question, validate_form


def main() -> None:
    print("=== Smart Form Filler (Event Registration) ===")
    text = input("Describe the registration in plain English: ").strip()

    intent = classify_intent(text)
    if intent != "event_registration":
        print(json.dumps({"status": "rejected", "reason": "Doesn't look like an event registration request."}, indent=2))
        sys.exit(0)

    data = extract_fields(text)
    missing = find_missing_fields(data)

    while missing:
        question = build_clarification_question(missing)
        print(f"\n Ai: {question}")
        answer = input("> ").strip()
        data = extract_fields(answer, existing=data)
        missing = find_missing_fields(data)

    model, error = validate_form(data)
    if error:
        print("\nValidation failed:\n", error)
        sys.exit(1)

    print("\nRegistration complete:\n")
    print(json.dumps(model.model_dump(), indent=2))


if __name__ == "__main__":
    main()

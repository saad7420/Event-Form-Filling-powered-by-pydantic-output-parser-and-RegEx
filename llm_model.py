from __future__ import annotations

import os

from dotenv import load_dotenv

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

from models import EventRegistration

load_dotenv()

model = ChatOpenAI(
    model="zai-org/GLM-5.2",
    base_url="https://router.huggingface.co/v1",
    api_key=os.getenv("HF_TOKEN"),
    temperature=0
)

structured_llm = model.with_structured_output(EventRegistration)

# -------------------------------
# Intent Classification Prompt
# -------------------------------

intent_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """
You are an intent classifier.

Return ONLY one of these labels:

event_registration
other

Do not explain.
Return exactly one word.
""",
        ),
        ("human", "{text}"),
    ]
)

intent_chain = intent_prompt | model


def classify_intent_llm(text: str) -> str:
    response = intent_chain.invoke({"text": text})
    return response.content.strip().lower()


# -------------------------------
# Extraction Prompt
# -------------------------------

extract_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
You are an information extraction system.

Extract ONLY information that is explicitly stated.

Rules:

- Never infer.
- Never guess.
- Never fabricate values.
- If a field is not explicitly present, return null.
- Do not create fake email addresses.
- Do not assume ticket type.
- Do not assume attendee count.
- Do not assume parking preference.
- Do not assume dietary restrictions.
- Do not use the event name as the person's name.

Return only the extracted information.
"""
    ),
    ("human", "{text}")
])

extract_chain = extract_prompt | structured_llm


def extract_fields_llm(text: str) -> dict:
    result = extract_chain.invoke({"text": text})
    return result.model_dump()
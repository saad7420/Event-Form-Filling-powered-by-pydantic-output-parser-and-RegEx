
from __future__ import annotations
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field, EmailStr, field_validator


class TicketType(str, Enum):
    general = "general"
    vip = "vip"
    student = "student"


class EventRegistration(BaseModel):
    full_name: str = Field(..., min_length=2, description="Registrant's full name")
    email: EmailStr = Field(..., description="Registrant's email address")
    event_name: str = Field(..., description="Name of the event being registered for")
    ticket_type: TicketType = Field(..., description="Type of ticket purchased")
    num_attendees: int = Field(..., ge=1, le=10, description="Number of attendees (1-10)")
    dietary_restrictions: Optional[str] = Field(
        default=None, description="Any dietary restrictions, or None"
    )
    needs_parking: bool = Field(default=False, description="Whether a parking pass is needed")

    @field_validator("full_name")
    @classmethod
    def name_must_have_space(cls, v: str) -> str:
        if " " not in v.strip():
            raise ValueError("full_name should include both first and last name")
        return v.strip()

    model_config = {
        "use_enum_values": True,
    }


# The set of fields that MUST be present before we can validate successfully.
# Used by the clarification agent to decide what to ask about.
REQUIRED_FIELDS = ["full_name", "email", "event_name", "ticket_type", "num_attendees"]

FIELD_QUESTIONS = {
    "full_name": "What's the registrant's full name (first and last)?",
    "email": "What email address should we use for the registration?",
    "event_name": "Which event is this registration for?",
    "ticket_type": "Which ticket type — general, vip, or student?",
    "num_attendees": "How many attendees will there be (1-10)?",
}

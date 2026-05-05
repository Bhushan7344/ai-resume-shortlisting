from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

IntentType = Literal[
    "shortlist",
    "compare_candidates",
    "explain_match",
    "jd_question",
    "resume_question",
    "ats_lookup",
    "meta_system",
    "smalltalk",
]


class IntentClassification(BaseModel):
    """Structured output from the intent classification node."""

    intent_type: IntentType = Field(description="High-level routing intent.")
    slots: dict[str, str | int | float | None] = Field(
        default_factory=dict,
        description="Extracted ids or filters e.g. job_id, candidate_id.",
    )
    confidence: float = Field(ge=0.0, le=1.0, default=0.8)


def parse_intent(data: dict) -> IntentClassification:
    return IntentClassification.model_validate(data)

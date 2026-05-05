from __future__ import annotations

from pydantic import BaseModel, Field


class EvidenceSnippet(BaseModel):
    doc_id: str
    text: str
    score: float | None = None


class RankedCandidate(BaseModel):
    candidate_id: str
    score_breakdown: dict[str, float] = Field(
        default_factory=dict,
        description="Optional sub-scores e.g. skills_match, experience_match.",
    )
    evidence_snippets: list[EvidenceSnippet] = Field(default_factory=list)
    summary: str


class FinalResponse(BaseModel):
    """Validated user-facing JSON including optional ranked shortlist."""

    answer_text: str = Field(description="Plain-language answer for CLI display.")
    ranked_candidates: list[RankedCandidate] = Field(default_factory=list)
    citations: list[EvidenceSnippet] = Field(
        default_factory=list,
        description="General retrieved evidence not tied to a single candidate row.",
    )
    trace_ref: str | None = Field(
        default=None,
        description="Opaque id or note pointing to internal trace (optional).",
    )

from __future__ import annotations

from pydantic import BaseModel, Field


class ATSListApplicantsInput(BaseModel):
    job_id: str


class ATSListApplicantsRow(BaseModel):
    candidate_id: str
    full_name: str
    applied_at: str
    stage: str


class ATSListApplicantsOutput(BaseModel):
    job_id: str
    applicants: list[ATSListApplicantsRow]


class ATSGetCandidateInput(BaseModel):
    candidate_id: str


class ATSGetCandidateOutput(BaseModel):
    candidate_id: str
    full_name: str | None
    email: str | None
    skills: list[str]
    title: str | None


class RAGRetrieveInput(BaseModel):
    """Arguments when retrieval is invoked as a tool."""

    query: str = Field(description="Semantic search query.")
    top_k: int = Field(default=6, ge=1, le=24)


class RAGRetrieveChunk(BaseModel):
    doc_id: str
    snippet: str
    score: float | None = None
    metadata: dict[str, str | int | float | None] = Field(default_factory=dict)


class RAGRetrieveOutput(BaseModel):
    query: str
    chunks: list[RAGRetrieveChunk]


class ToolEnvelope(BaseModel):
    """Normalized tool response stored in graph state."""

    tool_name: str
    ok: bool
    payload: dict = Field(default_factory=dict)
    error: str | None = None

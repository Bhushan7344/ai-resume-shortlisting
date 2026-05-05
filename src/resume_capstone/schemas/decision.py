from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

NextAction = Literal["retrieve", "tool", "direct"]


class DecisionOutput(BaseModel):
    """Router decision after intent; drives conditional LangGraph edges."""

    action: NextAction = Field(description="retrieve | tool | direct")
    tool_name: str | None = Field(
        default=None,
        description="When action=tool, which structured tool (e.g. ats_list_applicants).",
    )
    tool_args_json: dict[str, str | int | float | None] | None = Field(
        default=None,
        description="Structured args for the tool.",
    )
    query_for_retrieval: str | None = Field(
        default=None,
        description="When action=retrieve, standalone query optimized for embeddings search.",
    )
    reason: str = Field(description="Short rationale for traceability.")

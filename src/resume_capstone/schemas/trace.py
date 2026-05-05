from __future__ import annotations

from datetime import datetime, timezone

from pydantic import BaseModel, Field


class TraceStep(BaseModel):
    node: str
    input_summary: str | None = None
    output_json: dict | None = None
    ts: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat(),
    )


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()

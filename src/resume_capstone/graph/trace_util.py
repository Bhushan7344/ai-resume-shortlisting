from __future__ import annotations

from typing import Any

from resume_capstone.graph.state import GraphState
from resume_capstone.schemas.trace import TraceStep


def extend_trace(
    state: GraphState,
    *,
    node: str,
    input_summary: str | None,
    output_json: dict[str, Any] | None,
) -> list[dict[str, Any]]:
    steps = list(state.get("trace_steps") or [])
    steps.append(
        TraceStep(
            node=node,
            input_summary=input_summary,
            output_json=output_json,
        ).model_dump(mode="json"),
    )
    return steps

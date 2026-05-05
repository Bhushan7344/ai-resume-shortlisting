from __future__ import annotations

import json

from resume_capstone.graph.state import GraphState
from resume_capstone.graph.trace_util import extend_trace
from resume_capstone.schemas.decision import DecisionOutput
from resume_capstone.tools.execute import execute_named_tool


def tool_execution_node(state: GraphState) -> GraphState:
    decision_raw = state.get("decision_payload") or {}
    try:
        decision = DecisionOutput.model_validate(decision_raw)
        tool_name = decision.tool_name or ""
        args = decision.tool_args_json or {}
        envelope = execute_named_tool(tool_name, args)
    except Exception as exc:  # noqa: BLE001
        from resume_capstone.schemas.tools_io import ToolEnvelope

        envelope = ToolEnvelope(
            tool_name="unknown",
            ok=False,
            payload={},
            error=repr(exc),
        )

    prev = list(state.get("tool_results") or [])
    merged = prev + [envelope.model_dump(mode="json")]
    trace = extend_trace(
        state,
        node="tool_execution",
        input_summary=json.dumps(decision_raw)[:800],
        output_json=envelope.model_dump(mode="json"),
    )
    return {"tool_results": merged, "trace_steps": trace}

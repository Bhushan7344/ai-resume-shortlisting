from __future__ import annotations

import json

from resume_capstone.graph.state import GraphState
from resume_capstone.graph.trace_util import extend_trace
from resume_capstone.schemas.decision import DecisionOutput
from resume_capstone.tools.rag_tool import retrieval_or_err


def retrieval_node(state: GraphState) -> GraphState:
    query = state.get("user_query", "")
    decision_raw = state.get("decision_payload") or {}
    try:
        decision = DecisionOutput.model_validate(decision_raw)
        lookup_q = decision.query_for_retrieval or query
    except Exception:
        lookup_q = query

    out, err = retrieval_or_err(lookup_q, top_k=6)
    snippets = [c.snippet for c in out.chunks]
    context = "\n\n---\n\n".join(snippets) if snippets else ""
    trace_json = {
        "query": lookup_q,
        "chunk_count": len(out.chunks),
        "error": err,
    }
    trace = extend_trace(
        state,
        node="retrieval",
        input_summary=lookup_q[:500],
        output_json=trace_json,
    )
    return {
        "retrieval_context": context,
        "trace_steps": trace,
    }

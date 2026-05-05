from __future__ import annotations

from typing import Any, TypedDict


class GraphState(TypedDict, total=False):
    """Shared LangGraph state; JSON-friendly dict payloads for reproducibility."""

    user_query: str
    intent_payload: dict[str, Any]
    decision_payload: dict[str, Any]
    retrieval_context: str
    tool_results: list[dict[str, Any]]
    final_response: dict[str, Any]
    trace_steps: list[dict[str, Any]]

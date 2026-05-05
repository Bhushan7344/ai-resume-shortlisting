from __future__ import annotations

from typing import Literal

from langgraph.graph import END, StateGraph

from resume_capstone.graph.nodes import (
    decision_node,
    intent_classification_node,
    response_generator_node,
    retrieval_node,
    tool_execution_node,
)
from resume_capstone.graph.state import GraphState


def route_after_decision(state: GraphState) -> Literal["retrieve", "tool", "direct"]:
    payload = state.get("decision_payload") or {}
    raw = payload.get("action") or "direct"
    if raw in {"retrieve", "tool", "direct"}:
        return raw  # type: ignore[return-value]
    return "direct"


def build_resume_agent_graph():  # type: ignore[no-untyped-def]
    workflow = StateGraph(GraphState)
    workflow.add_node("intent_classification", intent_classification_node)
    workflow.add_node("decision", decision_node)
    workflow.add_node("retrieval", retrieval_node)
    workflow.add_node("tool_execution", tool_execution_node)
    workflow.add_node("response_generator", response_generator_node)

    workflow.set_entry_point("intent_classification")
    workflow.add_edge("intent_classification", "decision")
    workflow.add_conditional_edges(
        "decision",
        route_after_decision,
        {
            "retrieve": "retrieval",
            "tool": "tool_execution",
            "direct": "response_generator",
        },
    )
    workflow.add_edge("retrieval", "response_generator")
    workflow.add_edge("tool_execution", "response_generator")
    workflow.add_edge("response_generator", END)
    return workflow.compile()


_compiled = None


def get_compiled_graph():  # type: ignore[no-untyped-def]
    global _compiled
    if _compiled is None:
        _compiled = build_resume_agent_graph()
    return _compiled


def run_agent_turn(user_query: str) -> GraphState:
    graph = get_compiled_graph()
    return graph.invoke({"user_query": user_query})

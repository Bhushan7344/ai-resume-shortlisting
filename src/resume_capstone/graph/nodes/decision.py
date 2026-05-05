from __future__ import annotations

import json

from langchain_core.messages import HumanMessage, SystemMessage

from resume_capstone.graph.state import GraphState
from resume_capstone.graph.trace_util import extend_trace
from resume_capstone.llm import get_chat_llm
from resume_capstone.schemas.decision import DecisionOutput
from resume_capstone.schemas.intent import IntentClassification


def decision_node(state: GraphState) -> GraphState:
    query = state.get("user_query", "")
    intent_raw = state.get("intent_payload") or {}
    try:
        intent = IntentClassification.model_validate(intent_raw)
    except Exception:
        intent = IntentClassification(intent_type="resume_question", slots={}, confidence=0.2)

    tools_doc = (
        "Available tools (action=tool): "
        "ats_list_applicants(job_id) — rows from SQLite ATS; "
        "ats_get_candidate(candidate_id) — profile row; "
        "rag_retrieve(query, top_k) — semantic search over indexed resumes/JDs. "
        "Use action=retrieve when you want the graph's built-in RAG node (preferred for open knowledge questions). "
        "Use action=direct for greetings, schema-only questions, or when no extra data is needed."
    )

    try:
        llm = get_chat_llm()
        structured = llm.with_structured_output(DecisionOutput)
        messages = [
            SystemMessage(
                content=(
                    "You are the routing brain for a resume shortlisting assistant. "
                    f"{tools_doc} "
                    "Choose exactly one action: retrieve, tool, or direct. "
                    "If using tool, set tool_name and tool_args_json. "
                    "If using retrieve, set query_for_retrieval to a standalone search query. "
                    "When user asks to list applicants for a job, prefer action=tool with "
                    "ats_list_applicants and job_id from intent slots or text."
                ),
            ),
            HumanMessage(
                content=(
                    f"User query:\n{query}\n\n"
                    f"Intent JSON:\n{json.dumps(intent.model_dump(mode='json'), indent=2)}"
                ),
            ),
        ]
        decision: DecisionOutput = structured.invoke(messages)
        decision_dict = decision.model_dump(mode="json")
        trace = extend_trace(
            state,
            node="decision",
            input_summary=json.dumps(intent.model_dump(mode="json"))[:800],
            output_json=decision_dict,
        )
        return {"decision_payload": decision_dict, "trace_steps": trace}
    except Exception as exc:  # noqa: BLE001
        fallback = DecisionOutput(
            action="retrieve",
            tool_name=None,
            tool_args_json=None,
            query_for_retrieval=query,
            reason=f"Fallback due to error: {exc!r}",
        )
        decision_dict = fallback.model_dump(mode="json")
        trace = extend_trace(
            state,
            node="decision",
            input_summary=query[:500],
            output_json={"error": repr(exc), "fallback": decision_dict},
        )
        return {"decision_payload": decision_dict, "trace_steps": trace}

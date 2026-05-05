from __future__ import annotations

from langchain_core.messages import HumanMessage, SystemMessage

from resume_capstone.graph.state import GraphState
from resume_capstone.graph.trace_util import extend_trace
from resume_capstone.llm import get_chat_llm
from resume_capstone.schemas.intent import IntentClassification


def intent_classification_node(state: GraphState) -> GraphState:
    query = state.get("user_query", "").strip()
    try:
        llm = get_chat_llm()
        structured = llm.with_structured_output(IntentClassification)
        messages = [
            SystemMessage(
                content=(
                    "You classify recruiter or hiring-manager questions about candidates, resumes, jobs, "
                    "or the screening workflow. Populate slots with identifiers when present "
                    "(e.g. job_id like JOB-001, candidate_id like CAND-001). "
                    "Use intent_type meta_system for schema/help questions."
                ),
            ),
            HumanMessage(content=f"User message:\n{query}"),
        ]
        parsed: IntentClassification = structured.invoke(messages)
        intent_dict = parsed.model_dump(mode="json")
        trace = extend_trace(
            state,
            node="intent_classification",
            input_summary=query[:500],
            output_json=intent_dict,
        )
        return {"intent_payload": intent_dict, "trace_steps": trace}
    except Exception as exc:  # noqa: BLE001
        fallback = IntentClassification(
            intent_type="resume_question",
            slots={},
            confidence=0.3,
        )
        intent_dict = fallback.model_dump(mode="json")
        trace = extend_trace(
            state,
            node="intent_classification",
            input_summary=query[:500],
            output_json={"error": repr(exc), "fallback": intent_dict},
        )
        return {"intent_payload": intent_dict, "trace_steps": trace}

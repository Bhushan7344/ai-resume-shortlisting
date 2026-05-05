from __future__ import annotations

import json

from langchain_core.messages import HumanMessage, SystemMessage

from resume_capstone.graph.state import GraphState
from resume_capstone.graph.trace_util import extend_trace
from resume_capstone.llm import get_chat_llm
from resume_capstone.schemas.final import FinalResponse


def response_generator_node(state: GraphState) -> GraphState:
    query = state.get("user_query", "")
    intent = state.get("intent_payload") or {}
    retrieval = state.get("retrieval_context") or ""
    tools = state.get("tool_results") or []

    intent_type = intent.get("intent_type") if isinstance(intent, dict) else None

    system = (
        "You finalize answers for recruiters. Use ONLY facts present in retrieval_context "
        "or tool_results. Never invent candidate_id values—only ATS rows or resumes supply ids.\n\n"
        "Produce structured JSON matching FinalResponse:\n"
        "- For shortlisting or matching grounded in retrieval/tools: ranked_candidates with concise summaries "
        "and optional score_breakdown (0-1).\n"
        "- For smalltalk or meta_system: give a concise answer_text; ranked_candidates MUST be [], "
        "citations SHOULD be []; trace_ref SHOULD be null. Do NOT fabricate example candidates.\n\n"
        f"(Detected intent_type from classifier: {intent_type!s})"
    )
    blob = json.dumps(
        {
            "intent": intent,
            "retrieval_context_excerpt": retrieval[:6000],
            "tool_results": tools,
        },
        indent=2,
    )
    try:
        llm = get_chat_llm()
        structured = llm.with_structured_output(FinalResponse)
        messages = [
            SystemMessage(content=system),
            HumanMessage(
                content=(
                    f"User question:\n{query}\n\n"
                    f"Structured context (JSON):\n{blob}\n\n"
                    "If tool_results include ATS rows, mention them explicitly in answer_text."
                ),
            ),
        ]
        final: FinalResponse = structured.invoke(messages)
        final_dict = final.model_dump(mode="json")
        grounded = bool(retrieval.strip() or tools)
        if intent_type in ("smalltalk", "meta_system"):
            final_dict["ranked_candidates"] = []
            if not grounded:
                final_dict["citations"] = []
                final_dict["trace_ref"] = None
        trace = extend_trace(
            state,
            node="response_generator",
            input_summary=query[:500],
            output_json={"final_keys": list(final_dict.keys())},
        )
        return {"final_response": final_dict, "trace_steps": trace}
    except Exception as exc:  # noqa: BLE001
        fallback = FinalResponse(
            answer_text=f"Model error while generating structured response: {exc!r}",
            ranked_candidates=[],
            citations=[],
            trace_ref="error",
        )
        final_dict = fallback.model_dump(mode="json")
        trace = extend_trace(
            state,
            node="response_generator",
            input_summary=query[:500],
            output_json={"error": repr(exc), "fallback": final_dict},
        )
        return {"final_response": final_dict, "trace_steps": trace}

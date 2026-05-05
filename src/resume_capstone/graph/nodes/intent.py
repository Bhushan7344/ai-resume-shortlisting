from __future__ import annotations

import re

from langchain_core.messages import HumanMessage, SystemMessage

from resume_capstone.graph.state import GraphState
from resume_capstone.graph.trace_util import extend_trace
from resume_capstone.llm import get_chat_llm
from resume_capstone.schemas.intent import IntentClassification

_SMALLTALK_RE = re.compile(
    r"^(hi|hello|hey|good\s+(morning|afternoon|evening))\b",
    re.IGNORECASE,
)


def _looks_like_smalltalk(query: str) -> bool:
    q = query.strip().lower()
    if not q or len(q) > 140:
        return False
    if _SMALLTALK_RE.match(q.strip()):
        return True
    for phrase in (
        "what can you do",
        "who are you",
        "your capabilities",
        "capabilities do you",
    ):
        if phrase in q:
            return True
    return False


def intent_classification_node(state: GraphState) -> GraphState:
    query = state.get("user_query", "").strip()
    if _looks_like_smalltalk(query):
        parsed = IntentClassification(
            intent_type="smalltalk",
            slots={},
            confidence=0.99,
        )
        intent_dict = parsed.model_dump(mode="json")
        trace = extend_trace(
            state,
            node="intent_classification",
            input_summary=query[:500],
            output_json={**intent_dict, "route": "heuristic_smalltalk"},
        )
        return {"intent_payload": intent_dict, "trace_steps": trace}
    try:
        llm = get_chat_llm()
        structured = llm.with_structured_output(IntentClassification)
        messages = [
            SystemMessage(
                content=(
                    "You classify recruiter or hiring-manager questions about candidates, resumes, jobs, "
                    "or screening workflow. Populate slots when the user mentions clear ids "
                    "(job_id JOB-XXX, candidate_id CAND-XXX).\n\n"
                    "intent_type MUST be chosen carefully:\n"
                    "- smalltalk: greetings, thanks, casual openers ('hi', 'hello'), or 'what can you do?'.\n"
                    "- meta_system: questions about prompts, schemas, APIs, JSON output fields.\n"
                    "- compare_candidates: only when comparing specific candidates or implying ranked comparison "
                    "with real hiring context—not for generic assistant intros.\n"
                    "- ats_lookup: listing applicants / pipeline rows / who applied.\n"
                    "- jd_question / resume_question: content questions about postings or resumes.\n"
                    "- explain_match / shortlist: screening rationales.\n"
                    "Never treat a generic greeting as compare_candidates."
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

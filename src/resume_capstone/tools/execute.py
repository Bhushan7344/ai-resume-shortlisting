from __future__ import annotations

from pydantic import ValidationError

from resume_capstone.schemas.tools_io import (
    ATSGetCandidateInput,
    ATSGetCandidateOutput,
    ATSListApplicantsInput,
    ToolEnvelope,
)
from resume_capstone.tools.ats_db import get_candidate, list_applicants
from resume_capstone.tools.rag_tool import retrieval_wrapper_for_tool_execute


def execute_named_tool(tool_name: str, tool_args_json: dict | None) -> ToolEnvelope:
    args = dict(tool_args_json or {})
    name = tool_name.strip()
    try:
        if name == "ats_list_applicants":
            parsed = ATSListApplicantsInput.model_validate(args)
            out = list_applicants(parsed.job_id)
            return ToolEnvelope(
                tool_name=name,
                ok=True,
                payload=out.model_dump(),
            )
        if name == "ats_get_candidate":
            parsed = ATSGetCandidateInput.model_validate(args)
            out: ATSGetCandidateOutput = get_candidate(parsed.candidate_id)
            return ToolEnvelope(
                tool_name=name,
                ok=True,
                payload=out.model_dump(),
            )
        if name == "rag_retrieve":
            out_ret = retrieval_wrapper_for_tool_execute(args)
            return ToolEnvelope(
                tool_name=name,
                ok=True,
                payload=out_ret.model_dump(),
            )
        raise ValueError(f"Unknown tool: {name}")
    except (ValidationError, RuntimeError, ValueError) as exc:
        return ToolEnvelope(
            tool_name=name,
            ok=False,
            payload={},
            error=str(exc),
        )

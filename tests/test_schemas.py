from __future__ import annotations

import pytest

from resume_capstone.schemas.decision import DecisionOutput
from resume_capstone.schemas.final import FinalResponse
from resume_capstone.schemas.intent import IntentClassification


def test_intent_roundtrip() -> None:
    raw = {"intent_type": "ats_lookup", "slots": {"job_id": "JOB-001"}, "confidence": 0.9}
    model = IntentClassification.model_validate(raw)
    assert model.model_dump(mode="json") == raw


def test_decision_requires_action() -> None:
    with pytest.raises(Exception):
        DecisionOutput.model_validate({"reason": "missing action"})


def test_final_response_defaults() -> None:
    fr = FinalResponse(answer_text="hello")
    data = fr.model_dump(mode="json")
    assert data["ranked_candidates"] == []

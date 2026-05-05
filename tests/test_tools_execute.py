from __future__ import annotations

from pathlib import Path

import pytest

from resume_capstone.config import Settings
from resume_capstone.tools.ats_db import initialize_ats_database
from resume_capstone.tools.execute import execute_named_tool


@pytest.fixture()
def seeded_db(tmp_path: Path) -> Path:
    repo_root = Path(__file__).resolve().parents[1]
    seed_sql = repo_root / "data/ats/seed.sql"
    db_path = tmp_path / "ats.sqlite"
    initialize_ats_database(db_path, seed_sql)
    return db_path


def test_execute_list_applicants(monkeypatch: pytest.MonkeyPatch, seeded_db: Path) -> None:
    monkeypatch.setattr(
        "resume_capstone.config.get_settings",
        lambda: Settings(ats_db_path=seeded_db, embedding_provider="huggingface"),
    )
    env = execute_named_tool("ats_list_applicants", {"job_id": "JOB-001"})
    assert env.ok
    assert env.payload["job_id"] == "JOB-001"


def test_execute_unknown_tool() -> None:
    env = execute_named_tool("unknown_tool", {})
    assert not env.ok

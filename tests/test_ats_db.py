from __future__ import annotations

from pathlib import Path

import pytest

from resume_capstone.tools.ats_db import get_candidate, initialize_ats_database, list_applicants


@pytest.fixture()
def seeded_db(tmp_path: Path) -> Path:
    repo_root = Path(__file__).resolve().parents[1]
    seed_sql = repo_root / "data/ats/seed.sql"
    assert seed_sql.exists()
    db_path = tmp_path / "ats.sqlite"
    initialize_ats_database(db_path, seed_sql)
    return db_path


def test_list_applicants(seeded_db: Path) -> None:
    out = list_applicants("JOB-001", db_path=seeded_db)
    ids = [row.candidate_id for row in out.applicants]
    assert set(ids) == {"CAND-001", "CAND-002"}


def test_get_candidate(seeded_db: Path) -> None:
    row = get_candidate("CAND-001", db_path=seeded_db)
    assert row.full_name == "Alex Rivera"
    assert "Kubernetes" in row.skills

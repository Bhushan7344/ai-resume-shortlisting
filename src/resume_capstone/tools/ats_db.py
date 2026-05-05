from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from resume_capstone.paths import REPO_ROOT
from resume_capstone.schemas.tools_io import (
    ATSGetCandidateOutput,
    ATSListApplicantsOutput,
    ATSListApplicantsRow,
)


def initialize_ats_database(db_path: Path, seed_sql_path: Path) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    try:
        sql = seed_sql_path.read_text(encoding="utf-8")
        conn.executescript(sql)
        conn.commit()
    finally:
        conn.close()


def ensure_ats_seeded(settings_db_path: Path | None = None) -> Path:
    from resume_capstone.config import get_settings

    settings = get_settings()
    db_path = settings_db_path or settings.ats_db_path
    seed_path = REPO_ROOT / "data/ats/seed.sql"
    if not db_path.exists():
        initialize_ats_database(db_path, seed_path)
    return db_path


def list_applicants(job_id: str, db_path: Path | None = None) -> ATSListApplicantsOutput:
    path = ensure_ats_seeded(db_path)
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    try:
        cursor = conn.execute(
            """
            SELECT c.candidate_id, c.full_name, a.applied_at, a.stage
            FROM applications a
            JOIN candidates c ON c.candidate_id = a.candidate_id
            WHERE a.job_id = ?
            ORDER BY a.applied_at
            """,
            (job_id,),
        )
        rows = [
            ATSListApplicantsRow(
                candidate_id=str(r["candidate_id"]),
                full_name=str(r["full_name"]),
                applied_at=str(r["applied_at"]),
                stage=str(r["stage"]),
            )
            for r in cursor.fetchall()
        ]
        return ATSListApplicantsOutput(job_id=job_id, applicants=rows)
    finally:
        conn.close()


def get_candidate(candidate_id: str, db_path: Path | None = None) -> ATSGetCandidateOutput:
    path = ensure_ats_seeded(db_path)
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    try:
        row = conn.execute(
            "SELECT candidate_id, full_name, email, headline, skills FROM candidates WHERE candidate_id = ?",
            (candidate_id,),
        ).fetchone()
        if row is None:
            return ATSGetCandidateOutput(
                candidate_id=candidate_id,
                full_name=None,
                email=None,
                skills=[],
                title=None,
            )
        raw_skills = row["skills"] or "[]"
        try:
            skills = list(json.loads(raw_skills))
        except json.JSONDecodeError:
            skills = []
        return ATSGetCandidateOutput(
            candidate_id=str(row["candidate_id"]),
            full_name=row["full_name"],
            email=row["email"],
            skills=[str(s) for s in skills],
            title=row["headline"],
        )
    finally:
        conn.close()

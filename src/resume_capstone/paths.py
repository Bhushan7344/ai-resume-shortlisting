"""Repository root (directory that contains pyproject.toml and data/)."""

from __future__ import annotations

from pathlib import Path

# src/resume_capstone/paths.py -> parents[3] == project root
REPO_ROOT = Path(__file__).resolve().parent.parent.parent

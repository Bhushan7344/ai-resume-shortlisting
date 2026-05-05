from resume_capstone.paths import REPO_ROOT


def test_repo_root_points_at_project() -> None:
    assert (REPO_ROOT / "pyproject.toml").exists()
    assert (REPO_ROOT / "data/ats/seed.sql").exists()

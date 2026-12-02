from app.services.matcher import match_resume_to_job, recommend_roles
from app.services.skills import skill_names

RESUME = """Backend developer with 3 years building REST APIs in Python and FastAPI.
Designed PostgreSQL schemas with SQLAlchemy, containerised services with Docker, and used Git daily.
Wrote unit tests with pytest and automated deployments using GitHub Actions."""

JOB = """We need a Backend Engineer with strong Python, FastAPI, PostgreSQL and Docker experience.
Experience with Kubernetes and AWS is a plus. You will build REST APIs and write unit tests."""


def test_skill_extraction_respects_boundaries():
    names = skill_names("Built apps with JavaScript and C++.")
    assert "JavaScript" in names and "C++" in names
    assert "Java" not in names


def test_aliases_resolve_to_canonical_names():
    assert "PostgreSQL" in skill_names("Worked with postgres daily")
    assert "Scikit-learn" in skill_names("trained models with sklearn")


def test_match_reports_matched_and_missing():
    result = match_resume_to_job(RESUME, skill_names(RESUME), JOB, skill_names(JOB))
    assert "Python" in result["matched_skills"]
    assert "Kubernetes" in result["missing_skills"]
    assert 0 < result["match_score"] <= 100


def test_better_resume_scores_higher():
    weak = "Marketing intern who ran social media campaigns and wrote blog posts."
    strong = match_resume_to_job(RESUME, skill_names(RESUME), JOB, skill_names(JOB))["match_score"]
    low = match_resume_to_job(weak, skill_names(weak), JOB, skill_names(JOB))["match_score"]
    assert strong > low


def test_recommend_roles_ranks_backend_first():
    roles = recommend_roles(RESUME, skill_names(RESUME), top_n=3)
    assert roles[0]["role"] in {"Backend Developer", "Full-Stack Developer"}

from functools import lru_cache

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .skills import DATA_DIR

TOKEN_PATTERN = r"[A-Za-z][A-Za-z0-9+#.]*"
# Resume-vs-job-description cosine similarity rarely exceeds ~0.5 even for strong matches,
# so we rescale it to a 0-1 range before blending it with skill coverage.
COSINE_CEILING = 0.45
SKILL_WEIGHT = 0.6
TEXT_WEIGHT = 0.4


def _vectorizer() -> TfidfVectorizer:
    return TfidfVectorizer(
        lowercase=True,
        stop_words="english",
        ngram_range=(1, 2),
        token_pattern=TOKEN_PATTERN,
        sublinear_tf=True,
    )


def text_similarity(resume_text: str, job_text: str) -> float:
    """TF-IDF cosine similarity between two documents, in [0, 1]."""
    if not resume_text.strip() or not job_text.strip():
        return 0.0
    matrix = _vectorizer().fit_transform([resume_text, job_text])
    return float(cosine_similarity(matrix[0], matrix[1])[0, 0])


def match_resume_to_job(resume_text: str, resume_skills: list[str], job_text: str, job_skills: list[str]) -> dict:
    cosine = text_similarity(resume_text, job_text)
    text_score = min(1.0, cosine / COSINE_CEILING)

    resume_set = {s.lower() for s in resume_skills}
    matched = [s for s in job_skills if s.lower() in resume_set]
    missing = [s for s in job_skills if s.lower() not in resume_set]

    coverage = (len(matched) / len(job_skills)) if job_skills else None
    final = SKILL_WEIGHT * coverage + TEXT_WEIGHT * text_score if coverage is not None else text_score

    return {
        "match_score": round(final * 100, 1),
        "text_similarity": round(cosine * 100, 1),
        "skill_coverage": round(coverage * 100, 1) if coverage is not None else None,
        "matched_skills": matched,
        "missing_skills": missing,
    }


@lru_cache(maxsize=1)
def load_roles() -> pd.DataFrame:
    df = pd.read_csv(DATA_DIR / "job_roles.csv")
    df["skills_list"] = df["required_skills"].str.split("|")
    # Repeat skills so they weigh more than prose in the role document.
    df["document"] = df["description"] + " " + df["required_skills"].str.replace("|", " ", regex=False)
    return df


def recommend_roles(resume_text: str, resume_skills: list[str], top_n: int = 5) -> list[dict]:
    roles = load_roles()
    vec = _vectorizer()
    matrix = vec.fit_transform(roles["document"].tolist() + [resume_text])
    sims = cosine_similarity(matrix[-1], matrix[:-1]).ravel()

    resume_set = {s.lower() for s in resume_skills}
    results = []
    for i, row in enumerate(roles.itertuples(index=False)):
        required = row.skills_list
        matched = [s for s in required if s.lower() in resume_set]
        missing = [s for s in required if s.lower() not in resume_set]
        coverage = len(matched) / len(required)
        text_score = min(1.0, float(sims[i]) / COSINE_CEILING)
        score = 0.6 * coverage + 0.4 * text_score
        results.append(
            {
                "role": row.role,
                "description": row.description,
                "score": round(score * 100, 1),
                "skill_coverage": round(coverage * 100, 1),
                "matched_skills": matched,
                "missing_skills": missing,
            }
        )

    order = np.argsort([-r["score"] for r in results])
    return [results[i] for i in order[:top_n]]

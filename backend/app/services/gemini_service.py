import json
import logging
import re

from ..config import settings

log = logging.getLogger(__name__)

PROMPT = """You are an expert technical recruiter and resume coach.
Analyse the resume against the job description and respond with ONLY a JSON object (no markdown) with these keys:
  "summary": string, 2-3 sentences on overall fit,
  "strengths": array of 3-5 short strings grounded in the resume,
  "weaknesses": array of 3-5 short strings,
  "improvements": array of 4-6 specific, actionable resume edits,
  "rewritten_bullets": array of 2-3 objects {{"original": string, "improved": string}} taken from or inspired by real resume lines,
  "interview_questions": array of 4-5 questions this candidate should prepare for.
Never invent employers, degrees or metrics the resume does not support; if suggesting a metric, mark it as a placeholder like [X%].

JOB TITLE: {job_title}
COMPATIBILITY SCORE (computed): {score}/100
SKILLS MATCHED: {matched}
SKILLS MISSING: {missing}

JOB DESCRIPTION:
{job_description}

RESUME:
{resume_text}
"""


def _fallback(job_title: str, score: float, matched: list[str], missing: list[str]) -> dict:
    top_missing = missing[:5]
    return {
        "summary": (
            f"Your resume scores {score}/100 for {job_title}. "
            f"It already covers {len(matched)} of the skills in the posting"
            + (f" and is missing {len(missing)}." if missing else ".")
        ),
        "strengths": [f"Mentions {s}, which the job asks for." for s in matched[:5]] or ["No direct skill overlap detected yet."],
        "weaknesses": [f"No evidence of {s} on the resume." for s in top_missing] or ["No major skill gaps detected."],
        "improvements": [
            f"If you have used {s}, add it to a project or experience bullet with a concrete outcome." for s in top_missing
        ]
        + [
            "Mirror the job description's wording where it is truthful, so keyword scanners pick it up.",
            "Start each bullet with a strong verb and add a measurable result.",
        ],
        "rewritten_bullets": [],
        "interview_questions": [f"Tell us about your experience with {s}." for s in (matched[:3] + top_missing[:2])],
    }


def _parse_json(text: str) -> dict:
    text = text.strip()
    text = re.sub(r"^```(?:json)?|```$", "", text, flags=re.MULTILINE).strip()
    return json.loads(text)


def generate_feedback(
    resume_text: str,
    job_description: str,
    job_title: str,
    score: float,
    matched: list[str],
    missing: list[str],
) -> tuple[dict, str]:
    """Return (feedback_dict, source) where source is 'gemini' or 'fallback'."""
    if not settings.gemini_api_key:
        return _fallback(job_title, score, matched, missing), "fallback"

    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=settings.gemini_api_key)
        prompt = PROMPT.format(
            job_title=job_title,
            score=score,
            matched=", ".join(matched) or "none",
            missing=", ".join(missing) or "none",
            job_description=job_description[:6000],
            resume_text=resume_text[:8000],
        )
        response = client.models.generate_content(
            model=settings.gemini_model,
            contents=prompt,
            config=types.GenerateContentConfig(response_mime_type="application/json", temperature=0.4),
        )
        data = _parse_json(response.text)
        for key in ("summary", "strengths", "weaknesses", "improvements", "rewritten_bullets", "interview_questions"):
            data.setdefault(key, [] if key != "summary" else "")
        return data, "gemini"
    except Exception:
        log.exception("Gemini call failed; using rule-based feedback")
        return _fallback(job_title, score, matched, missing), "fallback"

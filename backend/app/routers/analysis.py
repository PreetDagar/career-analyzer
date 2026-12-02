from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import get_current_user
from ..models import Analysis, Resume, User
from ..schemas import (
    AnalysisIn,
    AnalysisOut,
    AnalysisSummary,
    CareerPathIn,
    CareerPathOut,
    StatsOut,
)
from ..services.gemini_service import generate_feedback
from ..services.matcher import match_resume_to_job, recommend_roles
from ..services.skills import skill_names

router = APIRouter(prefix="/api", tags=["analysis"])


def _owned_resume(db: Session, user: User, resume_id: int) -> Resume:
    resume = db.get(Resume, resume_id)
    if not resume or resume.user_id != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Resume not found.")
    return resume


def _to_out(a: Analysis) -> AnalysisOut:
    return AnalysisOut(
        id=a.id,
        resume_id=a.resume_id,
        resume_filename=a.resume.filename,
        job_title=a.job_title,
        match_score=a.match_score,
        text_similarity=a.text_similarity,
        skill_coverage=a.skill_coverage,
        matched_skills=a.matched_skills,
        missing_skills=a.missing_skills,
        ai_feedback=a.ai_feedback,
        ai_source=a.ai_source,
        created_at=a.created_at,
    )


@router.post("/analyses", response_model=AnalysisOut, status_code=status.HTTP_201_CREATED)
def create_analysis(body: AnalysisIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    resume = _owned_resume(db, user, body.resume_id)
    job_title = body.job_title.strip() or "Target role"

    resume_skills = [s["name"] for s in resume.skills]
    job_skills = skill_names(body.job_description)
    result = match_resume_to_job(resume.raw_text, resume_skills, body.job_description, job_skills)

    feedback, source = generate_feedback(
        resume.raw_text,
        body.job_description,
        job_title,
        result["match_score"],
        result["matched_skills"],
        result["missing_skills"],
    )

    analysis = Analysis(
        user_id=user.id,
        resume_id=resume.id,
        job_title=job_title,
        job_description=body.job_description,
        ai_feedback=feedback,
        ai_source=source,
        **result,
    )
    db.add(analysis)
    db.commit()
    db.refresh(analysis)
    return _to_out(analysis)


@router.get("/analyses", response_model=list[AnalysisSummary])
def list_analyses(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.scalars(select(Analysis).where(Analysis.user_id == user.id).order_by(Analysis.created_at.desc())).all()
    return [
        AnalysisSummary(
            id=a.id,
            resume_filename=a.resume.filename,
            job_title=a.job_title,
            match_score=a.match_score,
            missing_count=len(a.missing_skills),
            created_at=a.created_at,
        )
        for a in rows
    ]


@router.get("/analyses/{analysis_id}", response_model=AnalysisOut)
def get_analysis(analysis_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    a = db.get(Analysis, analysis_id)
    if not a or a.user_id != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Analysis not found.")
    return _to_out(a)


@router.delete("/analyses/{analysis_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_analysis(analysis_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    a = db.get(Analysis, analysis_id)
    if not a or a.user_id != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Analysis not found.")
    db.delete(a)
    db.commit()


@router.post("/career-paths", response_model=list[CareerPathOut])
def career_paths(body: CareerPathIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    resume = _owned_resume(db, user, body.resume_id)
    return recommend_roles(resume.raw_text, [s["name"] for s in resume.skills], body.top_n)


@router.get("/stats", response_model=StatsOut)
def stats(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    resume_count = db.scalar(select(func.count(Resume.id)).where(Resume.user_id == user.id)) or 0
    count, avg, best = db.execute(
        select(func.count(Analysis.id), func.avg(Analysis.match_score), func.max(Analysis.match_score)).where(
            Analysis.user_id == user.id
        )
    ).one()
    recent = db.scalars(
        select(Analysis.match_score).where(Analysis.user_id == user.id).order_by(Analysis.created_at.desc()).limit(12)
    ).all()
    return StatsOut(
        resume_count=resume_count,
        analysis_count=count or 0,
        average_score=round(float(avg), 1) if avg is not None else None,
        best_score=float(best) if best is not None else None,
        recent_scores=list(reversed([float(s) for s in recent])),
    )

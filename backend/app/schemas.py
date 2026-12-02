from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class RegisterIn(BaseModel):
    full_name: str = Field(min_length=1, max_length=120)
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)  # bcrypt ignores bytes past 72


class LoginIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=72)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: EmailStr
    full_name: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class SkillOut(BaseModel):
    name: str
    category: str


class ResumeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    filename: str
    page_count: int
    char_count: int
    skills: list[SkillOut]
    created_at: datetime


class AnalysisIn(BaseModel):
    resume_id: int
    job_title: str = Field(default="Target role", max_length=200)
    job_description: str = Field(min_length=40, max_length=20000)


class AnalysisOut(BaseModel):
    id: int
    resume_id: int
    resume_filename: str
    job_title: str
    match_score: float
    text_similarity: float
    skill_coverage: float | None
    matched_skills: list[str]
    missing_skills: list[str]
    ai_feedback: dict
    ai_source: str
    created_at: datetime


class AnalysisSummary(BaseModel):
    id: int
    resume_filename: str
    job_title: str
    match_score: float
    missing_count: int
    created_at: datetime


class CareerPathIn(BaseModel):
    resume_id: int
    top_n: int = Field(default=5, ge=1, le=13)


class CareerPathOut(BaseModel):
    role: str
    description: str
    score: float
    skill_coverage: float
    matched_skills: list[str]
    missing_skills: list[str]


class StatsOut(BaseModel):
    resume_count: int
    analysis_count: int
    average_score: float | None
    best_score: float | None
    recent_scores: list[float]

"""Candidate schemas."""

from datetime import date, datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field, ConfigDict


# ============================================================
# Candidate Profile
# ============================================================

class CandidateBase(BaseModel):
    """Base candidate fields."""
    email: EmailStr
    full_name: str = Field(..., min_length=1, max_length=255)
    headline: Optional[str] = Field(None, max_length=500)
    location: Optional[str] = Field(None, max_length=255)
    phone: Optional[str] = Field(None, max_length=50)
    linkedin_url: Optional[str] = Field(None, max_length=500)
    github_url: Optional[str] = Field(None, max_length=500)
    portfolio_url: Optional[str] = Field(None, max_length=500)
    summary: Optional[str] = None
    visa_status: Optional[str] = Field(None, max_length=100)
    notice_period_days: Optional[int] = Field(None, ge=0)
    salary_expectation_min: Optional[int] = Field(None, ge=0)
    salary_expectation_max: Optional[int] = Field(None, ge=0)
    salary_currency: str = Field(default="USD", pattern="^[A-Z]{3}$")
    preferred_locations: List[str] = Field(default_factory=list)
    preferred_employment_types: List[str] = Field(default_factory=list)
    remote_preference: Optional[str] = Field(None, max_length=50)


class CandidateCreate(CandidateBase):
    """Create candidate profile."""
    pass


class CandidateUpdate(BaseModel):
    """Update candidate profile."""
    full_name: Optional[str] = Field(None, min_length=1, max_length=255)
    headline: Optional[str] = Field(None, max_length=500)
    location: Optional[str] = Field(None, max_length=255)
    phone: Optional[str] = Field(None, max_length=50)
    linkedin_url: Optional[str] = Field(None, max_length=500)
    github_url: Optional[str] = Field(None, max_length=500)
    portfolio_url: Optional[str] = Field(None, max_length=500)
    summary: Optional[str] = None
    visa_status: Optional[str] = Field(None, max_length=100)
    notice_period_days: Optional[int] = Field(None, ge=0)
    salary_expectation_min: Optional[int] = Field(None, ge=0)
    salary_expectation_max: Optional[int] = Field(None, ge=0)
    salary_currency: Optional[str] = Field(None, pattern="^[A-Z]{3}$")
    preferred_locations: Optional[List[str]] = None
    preferred_employment_types: Optional[List[str]] = None
    remote_preference: Optional[str] = Field(None, max_length=50)


class CandidateResponse(CandidateBase):
    """Candidate profile response."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID
    created_at: datetime
    updated_at: datetime


# ============================================================
# Candidate Skills
# ============================================================

class CandidateSkillBase(BaseModel):
    """Base skill fields."""
    skill_name: str = Field(..., min_length=1, max_length=255)
    proficiency: str = Field(default="intermediate", pattern="^(beginner|intermediate|advanced|expert)$")
    category: Optional[str] = Field(None, max_length=100)
    years_experience: Optional[float] = Field(None, ge=0, le=50)
    is_verified: bool = False
    source: Optional[str] = Field(None, max_length=50)
    evidence: Optional[dict] = None


class CandidateSkillCreate(CandidateSkillBase):
    """Create skill."""
    pass


class CandidateSkillUpdate(BaseModel):
    """Update skill."""
    proficiency: Optional[str] = Field(None, pattern="^(beginner|intermediate|advanced|expert)$")
    category: Optional[str] = Field(None, max_length=100)
    years_experience: Optional[float] = Field(None, ge=0, le=50)
    is_verified: Optional[bool] = None
    source: Optional[str] = Field(None, max_length=50)
    evidence: Optional[dict] = None


class CandidateSkillResponse(CandidateSkillBase):
    """Skill response."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    candidate_id: UUID
    created_at: datetime
    updated_at: datetime


# ============================================================
# Candidate Experience
# ============================================================

class CandidateExperienceBase(BaseModel):
    """Base experience fields."""
    company: str = Field(..., min_length=1, max_length=255)
    title: str = Field(..., min_length=1, max_length=255)
    location: Optional[str] = Field(None, max_length=255)
    start_date: date
    end_date: Optional[date] = None
    is_current: bool = False
    description: Optional[str] = None
    achievements: Optional[List[str]] = None
    technologies: List[str] = Field(default_factory=list)
    employment_type: Optional[str] = Field(None, max_length=50)
    company_url: Optional[str] = Field(None, max_length=500)
    display_order: int = 0


class CandidateExperienceCreate(CandidateExperienceBase):
    """Create experience."""
    pass


class CandidateExperienceUpdate(BaseModel):
    """Update experience."""
    company: Optional[str] = Field(None, min_length=1, max_length=255)
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    location: Optional[str] = Field(None, max_length=255)
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    is_current: Optional[bool] = None
    description: Optional[str] = None
    achievements: Optional[List[str]] = None
    technologies: Optional[List[str]] = None
    employment_type: Optional[str] = Field(None, max_length=50)
    company_url: Optional[str] = Field(None, max_length=500)
    display_order: Optional[int] = None


class CandidateExperienceResponse(CandidateExperienceBase):
    """Experience response."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    candidate_id: UUID
    created_at: datetime
    updated_at: datetime


# ============================================================
# Candidate Education
# ============================================================

class CandidateEducationBase(BaseModel):
    """Base education fields."""
    institution: str = Field(..., min_length=1, max_length=255)
    degree: str = Field(..., min_length=1, max_length=255)
    field_of_study: Optional[str] = Field(None, max_length=255)
    location: Optional[str] = Field(None, max_length=255)
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    grade: Optional[str] = Field(None, max_length=100)
    activities: Optional[str] = None
    display_order: int = 0


class CandidateEducationCreate(CandidateEducationBase):
    """Create education."""
    pass


class CandidateEducationUpdate(BaseModel):
    """Update education."""
    institution: Optional[str] = Field(None, min_length=1, max_length=255)
    degree: Optional[str] = Field(None, min_length=1, max_length=255)
    field_of_study: Optional[str] = Field(None, max_length=255)
    location: Optional[str] = Field(None, max_length=255)
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    grade: Optional[str] = Field(None, max_length=100)
    activities: Optional[str] = None
    display_order: Optional[int] = None


class CandidateEducationResponse(CandidateEducationBase):
    """Education response."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    candidate_id: UUID
    created_at: datetime
    updated_at: datetime


# ============================================================
# Candidate Certifications
# ============================================================

class CandidateCertificationBase(BaseModel):
    """Base certification fields."""
    name: str = Field(..., min_length=1, max_length=255)
    issuer: str = Field(..., min_length=1, max_length=255)
    issue_date: Optional[date] = None
    expiry_date: Optional[date] = None
    credential_id: Optional[str] = Field(None, max_length=255)
    credential_url: Optional[str] = Field(None, max_length=500)
    display_order: int = 0


class CandidateCertificationCreate(CandidateCertificationBase):
    """Create certification."""
    pass


class CandidateCertificationUpdate(BaseModel):
    """Update certification."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    issuer: Optional[str] = Field(None, min_length=1, max_length=255)
    issue_date: Optional[date] = None
    expiry_date: Optional[date] = None
    credential_id: Optional[str] = Field(None, max_length=255)
    credential_url: Optional[str] = Field(None, max_length=500)
    display_order: Optional[int] = None


class CandidateCertificationResponse(CandidateCertificationBase):
    """Certification response."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    candidate_id: UUID
    created_at: datetime
    updated_at: datetime


# ============================================================
# Candidate Projects
# ============================================================

class CandidateProjectBase(BaseModel):
    """Base project fields."""
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    url: Optional[str] = Field(None, max_length=500)
    github_url: Optional[str] = Field(None, max_length=500)
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    technologies: List[str] = Field(default_factory=list)
    highlights: Optional[List[str]] = None
    display_order: int = 0


class CandidateProjectCreate(CandidateProjectBase):
    """Create project."""
    pass


class CandidateProjectUpdate(BaseModel):
    """Update project."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    url: Optional[str] = Field(None, max_length=500)
    github_url: Optional[str] = Field(None, max_length=500)
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    technologies: Optional[List[str]] = None
    highlights: Optional[List[str]] = None
    display_order: Optional[int] = None


class CandidateProjectResponse(CandidateProjectBase):
    """Project response."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    candidate_id: UUID
    created_at: datetime
    updated_at: datetime
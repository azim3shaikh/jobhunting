"""Job schemas."""

from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, Field, ConfigDict


# ============================================================
# Job
# ============================================================

class JobBase(BaseModel):
    """Base job fields."""
    source: str = Field(..., pattern="^(linkedin|indeed|company_api|manual)$")
    source_url: str = Field(..., max_length=1000)
    source_job_id: Optional[str] = Field(None, max_length=255)
    title: str = Field(..., min_length=1, max_length=500)
    company: str = Field(..., min_length=1, max_length=255)
    location: Optional[str] = Field(None, max_length=500)
    description: Optional[str] = None
    description_html: Optional[str] = None
    posted_date: Optional[datetime] = None
    expires_at: Optional[datetime] = None
    is_active: bool = True
    employment_type: Optional[str] = Field(None, max_length=50)
    experience_level: Optional[str] = Field(None, max_length=50)
    salary_min: Optional[int] = Field(None, ge=0)
    salary_max: Optional[int] = Field(None, ge=0)
    salary_currency: Optional[str] = Field(None, pattern="^[A-Z]{3}$")
    remote_policy: Optional[str] = Field(None, pattern="^(remote|hybrid|onsite|flexible)$")
    visa_sponsorship: Optional[bool] = None
    application_url: Optional[str] = Field(None, max_length=1000)
    company_logo_url: Optional[str] = Field(None, max_length=500)
    company_size: Optional[str] = Field(None, max_length=50)
    industry: Optional[str] = Field(None, max_length=100)


class JobCreate(JobBase):
    """Create job."""
    pass


class JobUpdate(BaseModel):
    """Update job."""
    title: Optional[str] = Field(None, min_length=1, max_length=500)
    company: Optional[str] = Field(None, min_length=1, max_length=255)
    location: Optional[str] = Field(None, max_length=500)
    description: Optional[str] = None
    description_html: Optional[str] = None
    is_active: Optional[bool] = None
    employment_type: Optional[str] = Field(None, max_length=50)
    experience_level: Optional[str] = Field(None, max_length=50)
    salary_min: Optional[int] = Field(None, ge=0)
    salary_max: Optional[int] = Field(None, ge=0)
    salary_currency: Optional[str] = Field(None, pattern="^[A-Z]{3}$")
    remote_policy: Optional[str] = Field(None, pattern="^(remote|hybrid|onsite|flexible)$")
    visa_sponsorship: Optional[bool] = None
    application_url: Optional[str] = Field(None, max_length=1000)
    company_logo_url: Optional[str] = Field(None, max_length=500)
    company_size: Optional[str] = Field(None, max_length=50)
    industry: Optional[str] = Field(None, max_length=100)


class JobResponse(JobBase):
    """Job response."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    scraped_at: datetime
    created_at: datetime
    updated_at: datetime


# ============================================================
# Job Search
# ============================================================

class JobSearchParams(BaseModel):
    """Job search/filter parameters."""
    query: Optional[str] = None
    source: Optional[str] = None
    location: Optional[str] = None
    company: Optional[str] = None
    employment_type: Optional[str] = None
    experience_level: Optional[str] = None
    remote_policy: Optional[str] = None
    visa_sponsorship: Optional[bool] = None
    salary_min: Optional[int] = None
    salary_max: Optional[int] = None
    posted_after: Optional[datetime] = None
    posted_before: Optional[datetime] = None
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)
    sort_by: str = Field(default="posted_date", pattern="^(posted_date|scraped_date|title|company)$")
    sort_order: str = Field(default="desc", pattern="^(asc|desc)$")


class JobSearchResponse(BaseModel):
    """Paginated job search response."""
    jobs: List[JobResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


# ============================================================
# Job Analysis
# ============================================================

class JobAnalysisBase(BaseModel):
    """Base job analysis fields."""
    title: Optional[str] = None
    company: Optional[str] = None
    location: Optional[str] = None
    employment_type: Optional[str] = None
    experience_level: Optional[str] = None
    salary_min: Optional[int] = None
    salary_max: Optional[int] = None
    salary_currency: Optional[str] = None
    remote_policy: Optional[str] = None
    visa_sponsorship: Optional[bool] = None
    required_skills: Optional[List[dict]] = None
    preferred_skills: Optional[List[dict]] = None
    nice_to_have_skills: Optional[List[dict]] = None
    responsibilities: Optional[List[str]] = None
    benefits: Optional[List[str]] = None
    culture_signals: Optional[dict] = None
    keywords: List[str] = Field(default_factory=list)
    model_version: Optional[str] = None
    confidence_score: Optional[float] = Field(None, ge=0, le=1)


class JobAnalysisCreate(JobAnalysisBase):
    """Create job analysis."""
    job_id: UUID


class JobAnalysisResponse(JobAnalysisBase):
    """Job analysis response."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    job_id: UUID
    analyzed_at: datetime
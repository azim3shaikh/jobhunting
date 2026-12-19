"""Application schemas."""

from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import AliasChoices, BaseModel, Field, ConfigDict


# ============================================================
# Application
# ============================================================

class ApplicationBase(BaseModel):
    """Base application fields."""
    cover_letter: Optional[str] = None
    status: str = Field(
        default="draft",
        pattern="^(draft|pending_approval|approved|submitting|submitted|under_review|interview_scheduled|interview_completed|offer_received|offer_accepted|offer_declined|rejected|withdrawn|archived)$"
    )
    source: Optional[str] = Field(None, pattern="^(manual|linkedin_easy_apply|company_portal|email|api)$")
    external_id: Optional[str] = Field(None, max_length=255)
    external_status: Optional[str] = Field(None, max_length=100)
    metadata: Optional[dict] = Field(default=None, validation_alias=AliasChoices("metadata", "extra_metadata"))


class ApplicationCreate(ApplicationBase):
    """Create application."""
    job_id: UUID
    resume_id: UUID
    candidate_id: UUID


class ApplicationUpdate(BaseModel):
    """Update application."""
    cover_letter: Optional[str] = None
    status: Optional[str] = Field(
        None,
        pattern="^(draft|pending_approval|approved|submitting|submitted|under_review|interview_scheduled|interview_completed|offer_received|offer_accepted|offer_declined|rejected|withdrawn|archived)$"
    )
    source: Optional[str] = Field(None, pattern="^(manual|linkedin_easy_apply|company_portal|email|api)$")
    external_id: Optional[str] = Field(None, max_length=255)
    external_status: Optional[str] = Field(None, max_length=100)
    metadata: Optional[dict] = Field(default=None, validation_alias=AliasChoices("metadata", "extra_metadata"))


class ApplicationResponse(ApplicationBase):
    """Application response."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    candidate_id: UUID
    job_id: UUID
    resume_id: UUID
    submitted_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime


class ApplicationWithDetails(ApplicationResponse):
    """Application with related job and resume details."""
    job: Optional["JobResponse"] = None
    resume: Optional["ResumeResponse"] = None
    timeline: List["ApplicationTimelineResponse"] = []


# ============================================================
# Application Timeline
# ============================================================

class ApplicationTimelineBase(BaseModel):
    """Base timeline fields."""
    status: str
    notes: Optional[str] = None
    changed_by: Optional[str] = Field(None, pattern="^(user|system|automation|external)$")
    metadata: Optional[dict] = Field(default=None, validation_alias=AliasChoices("metadata", "extra_metadata"))


class ApplicationTimelineCreate(ApplicationTimelineBase):
    """Create timeline entry."""
    application_id: UUID


class ApplicationTimelineResponse(ApplicationTimelineBase):
    """Timeline response."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    application_id: UUID
    created_at: datetime


# ============================================================
# Application Submit Request
# ============================================================

class ApplicationSubmitRequest(BaseModel):
    """Request to submit an application."""
    application_id: UUID
    confirm: bool = Field(..., description="User confirmation to submit")


# Forward reference resolution
from app.schemas.job import JobResponse
from app.schemas.resume import ResumeResponse
ApplicationWithDetails.model_rebuild()
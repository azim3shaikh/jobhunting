"""Shortlist schemas."""

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field, ConfigDict


class ShortlistBase(BaseModel):
    """Base shortlist fields."""
    match_score: Optional[float] = Field(None, ge=0, le=100)
    priority: int = Field(default=0, ge=0)
    notes: Optional[str] = None


class ShortlistCreate(ShortlistBase):
    """Create shortlist entry."""
    job_id: UUID
    candidate_id: UUID


class ShortlistUpdate(BaseModel):
    """Update shortlist entry."""
    match_score: Optional[float] = Field(None, ge=0, le=100)
    priority: Optional[int] = Field(None, ge=0)
    notes: Optional[str] = None
    removal_reason: Optional[str] = Field(None, max_length=255)


class ShortlistResponse(ShortlistBase):
    """Shortlist response."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    candidate_id: UUID
    job_id: UUID
    added_at: datetime
    reviewed_at: Optional[datetime] = None
    removed_at: Optional[datetime] = None
    removal_reason: Optional[str] = None


class ShortlistWithJob(ShortlistResponse):
    """Shortlist entry with job details."""
    job: Optional["JobResponse"] = None


# Forward reference resolution
from app.schemas.job import JobResponse
ShortlistWithJob.model_rebuild()
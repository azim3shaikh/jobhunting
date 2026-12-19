"""Job Match schemas."""

from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, Field, ConfigDict


class MatchDetails(BaseModel):
    """Detailed match scoring breakdown."""
    skill_match: float = Field(..., ge=0, le=100)
    experience_match: float = Field(..., ge=0, le=100)
    location_match: float = Field(..., ge=0, le=100)
    salary_match: float = Field(..., ge=0, le=100)
    culture_match: float = Field(..., ge=0, le=100)
    explanation: str


class JobMatchBase(BaseModel):
    """Base job match fields."""
    match_score: float = Field(..., ge=0, le=100)
    match_details: MatchDetails
    skill_gaps: Optional[dict] = None
    strengths: Optional[dict] = None
    status: str = Field(default="new", pattern="^(new|reviewed|shortlisted|applied|rejected|archived)$")


class JobMatchCreate(JobMatchBase):
    """Create job match."""
    job_id: UUID
    candidate_id: UUID


class JobMatchUpdate(BaseModel):
    """Update job match."""
    match_score: Optional[float] = Field(None, ge=0, le=100)
    match_details: Optional[MatchDetails] = None
    skill_gaps: Optional[dict] = None
    strengths: Optional[dict] = None
    status: Optional[str] = Field(None, pattern="^(new|reviewed|shortlisted|applied|rejected|archived)$")


class JobMatchResponse(JobMatchBase):
    """Job match response."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    job_id: UUID
    candidate_id: UUID
    created_at: datetime
    reviewed_at: Optional[datetime] = None


class MatchRequest(BaseModel):
    """Request to generate matches for a candidate."""
    candidate_id: UUID
    job_ids: Optional[List[UUID]] = None
    min_score: float = Field(default=0, ge=0, le=100)
    limit: int = Field(default=50, ge=1, le=200)


class MatchResponse(BaseModel):
    """Match generation response."""
    matches_created: int
    matches: List[JobMatchResponse]
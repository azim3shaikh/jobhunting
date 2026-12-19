"""Job Matching API routes."""

from typing import List, Optional
from uuid import UUID

from app.models.candidate import Candidate
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload

from app.api.deps import get_current_candidate, get_db
from app.models.job_match import JobMatch
from app.models.job import Job
from app.schemas.job_match import (
    JobMatchResponse,
    MatchRequest,
    MatchResponse,
)

router = APIRouter(prefix="/matches", tags=["Job Matching"])


@router.get("", response_model=List[JobMatchResponse])
async def list_matches(
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
    status_filter: Optional[str] = None,
    min_score: Optional[float] = None,
    limit: int = 50,
):
    """List job matches for current candidate."""
    stmt = select(JobMatch).where(JobMatch.candidate_id == candidate.id)

    if status_filter:
        stmt = stmt.where(JobMatch.status == status_filter)
    if min_score is not None:
        stmt = stmt.where(JobMatch.match_score >= min_score)

    stmt = stmt.order_by(JobMatch.match_score.desc()).limit(limit)

    result = await db.execute(stmt)
    return result.scalars().all()


@router.get("/{match_id}", response_model=JobMatchResponse)
async def get_match(
    match_id: str,
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """Get a specific job match."""
    result = await db.execute(
        select(JobMatch).where(
            JobMatch.id == match_id,
            JobMatch.candidate_id == candidate.id,
        )
    )
    match = result.scalar_one_or_none()
    if not match:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Match not found",
        )
    return match


@router.post("/generate", response_model=MatchResponse)
async def generate_matches(
    request: MatchRequest,
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """Generate job matches for candidate using AI."""
    # This would trigger the AI matching agent
    # For now, return a placeholder response
    return MatchResponse(
        matches_created=0,
        matches=[],
    )


@router.post("/{match_id}/review", response_model=JobMatchResponse)
async def review_match(
    match_id: str,
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """Mark a match as reviewed."""
    result = await db.execute(
        select(JobMatch).where(
            JobMatch.id == match_id,
            JobMatch.candidate_id == candidate.id,
        )
    )
    match = result.scalar_one_or_none()
    if not match:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Match not found",
        )

    match.status = "reviewed"
    match.reviewed_at = func.now()

    await db.commit()
    await db.refresh(match)
    return match


@router.delete("/{match_id}", status_code=status.HTTP_204_NO_CONTENT)
async def dismiss_match(
    match_id: str,
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """Dismiss/archive a match."""
    result = await db.execute(
        select(JobMatch).where(
            JobMatch.id == match_id,
            JobMatch.candidate_id == candidate.id,
        )
    )
    match = result.scalar_one_or_none()
    if not match:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Match not found",
        )

    match.status = "archived"
    await db.commit()
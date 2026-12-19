"""Shortlist API routes."""

from typing import List
from uuid import UUID

from app.models.candidate import Candidate
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.api.deps import get_current_candidate, get_db
from app.models.shortlist import Shortlist
from app.models.job import Job
from app.schemas.shortlist import (
    ShortlistCreate,
    ShortlistUpdate,
    ShortlistResponse,
    ShortlistWithJob,
)
from app.schemas.job import JobResponse

router = APIRouter(prefix="/shortlist", tags=["Shortlist"])


@router.get("", response_model=List[ShortlistWithJob])
async def list_shortlist(
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """Get user's shortlisted jobs with job details."""
    result = await db.execute(
        select(Shortlist)
        .where(
            Shortlist.candidate_id == candidate.id,
            Shortlist.removed_at.is_(None),
        )
        .options(selectinload(Shortlist.job))
        .order_by(Shortlist.priority.desc(), Shortlist.added_at.desc())
    )
    shortlist_items = result.scalars().all()

    # Build response with job details
    response = []
    for item in shortlist_items:
        response.append(ShortlistWithJob(
            **item.__dict__,
            job=JobResponse.model_validate(item.job) if item.job else None,
        ))
    return response


@router.post("", response_model=ShortlistResponse, status_code=status.HTTP_201_CREATED)
async def add_to_shortlist(
    shortlist_data: ShortlistCreate,
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """Add a job to shortlist."""
    # Verify job exists
    job_result = await db.execute(
        select(Job).where(Job.id == shortlist_data.job_id, Job.is_active == True)
    )
    if not job_result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found",
        )

    # Check if already in shortlist
    existing = await db.execute(
        select(Shortlist).where(
            Shortlist.candidate_id == candidate.id,
            Shortlist.job_id == shortlist_data.job_id,
        )
    )
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Job already in shortlist",
        )

    # Get match score if available
    from app.models.job_match import JobMatch
    match_result = await db.execute(
        select(JobMatch).where(
            JobMatch.candidate_id == candidate.id,
            JobMatch.job_id == shortlist_data.job_id,
        )
    )
    match = match_result.scalar_one_or_none()

    shortlist = Shortlist(
        candidate_id=candidate.id,
        job_id=shortlist_data.job_id,
        match_score=match.match_score if match else None,
        priority=shortlist_data.priority,
        notes=shortlist_data.notes,
    )
    db.add(shortlist)
    await db.commit()
    await db.refresh(shortlist)
    return shortlist


@router.patch("/{shortlist_id}", response_model=ShortlistResponse)
async def update_shortlist(
    shortlist_id: str,
    shortlist_data: ShortlistUpdate,
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """Update shortlist entry."""
    result = await db.execute(
        select(Shortlist).where(
            Shortlist.id == shortlist_id,
            Shortlist.candidate_id == candidate.id,
        )
    )
    shortlist = result.scalar_one_or_none()
    if not shortlist:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Shortlist entry not found",
        )

    for field, value in shortlist_data.model_dump(exclude_unset=True).items():
        if field == "removal_reason" and value:
            from datetime import datetime
            shortlist.removed_at = datetime.now()
        setattr(shortlist, field, value)

    await db.commit()
    await db.refresh(shortlist)
    return shortlist


@router.delete("/{shortlist_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_from_shortlist(
    shortlist_id: str,
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """Remove a job from shortlist."""
    result = await db.execute(
        select(Shortlist).where(
            Shortlist.id == shortlist_id,
            Shortlist.candidate_id == candidate.id,
        )
    )
    shortlist = result.scalar_one_or_none()
    if not shortlist:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Shortlist entry not found",
        )

    from datetime import datetime
    shortlist.removed_at = datetime.now()
    await db.commit()
"""Jobs API routes."""

from datetime import datetime
from typing import Optional
from uuid import UUID

from app.models.candidate import Candidate
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_, and_, text
from sqlalchemy.orm import selectinload

from app.api.deps import get_current_candidate, get_optional_candidate, get_db, get_pagination_params
from app.models.job import Job, JobAnalysis
from app.schemas.job import (
    JobCreate,
    JobUpdate,
    JobResponse,
    JobSearchParams,
    JobSearchResponse,
    JobAnalysisResponse,
)

router = APIRouter(prefix="/jobs", tags=["Jobs"])


# ============================================================
# Job Search & Listing
# ============================================================

@router.get("", response_model=JobSearchResponse)
async def search_jobs(
    candidate: Optional[Candidate] = Depends(get_optional_candidate),
    db: AsyncSession = Depends(get_db),
    query: Optional[str] = Query(None, description="Search query"),
    source: Optional[str] = Query(None),
    location: Optional[str] = Query(None),
    company: Optional[str] = Query(None),
    employment_type: Optional[str] = Query(None),
    experience_level: Optional[str] = Query(None),
    remote_policy: Optional[str] = Query(None),
    visa_sponsorship: Optional[bool] = Query(None),
    salary_min: Optional[int] = Query(None),
    salary_max: Optional[int] = Query(None),
    posted_after: Optional[datetime] = Query(None),
    posted_before: Optional[datetime] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    sort_by: str = Query("posted_date", pattern="^(posted_date|scraped_at|title|company)$"),
    sort_order: str = Query("desc", pattern="^(asc|desc)$"),
):
    """Search and filter jobs."""
    # Build query
    stmt = select(Job).where(Job.is_active == True)

    # Text search
    if query:
        search_term = f"%{query}%"
        stmt = stmt.where(
            or_(
                Job.title.ilike(search_term),
                Job.company.ilike(search_term),
                Job.description.ilike(search_term),
            )
        )

    # Filters
    if source:
        stmt = stmt.where(Job.source == source)
    if location:
        stmt = stmt.where(Job.location.ilike(f"%{location}%"))
    if company:
        stmt = stmt.where(Job.company.ilike(f"%{company}%"))
    if employment_type:
        stmt = stmt.where(Job.employment_type == employment_type)
    if experience_level:
        stmt = stmt.where(Job.experience_level == experience_level)
    if remote_policy:
        stmt = stmt.where(Job.remote_policy == remote_policy)
    if visa_sponsorship is not None:
        stmt = stmt.where(Job.visa_sponsorship == visa_sponsorship)
    if salary_min is not None:
        stmt = stmt.where(Job.salary_max >= salary_min)
    if salary_max is not None:
        stmt = stmt.where(Job.salary_min <= salary_max)
    if posted_after:
        stmt = stmt.where(Job.posted_date >= posted_after)
    if posted_before:
        stmt = stmt.where(Job.posted_date <= posted_before)

    # Sorting
    sort_column = getattr(Job, sort_by, Job.posted_date)
    if sort_order == "desc":
        stmt = stmt.order_by(sort_column.desc())
    else:
        stmt = stmt.order_by(sort_column.asc())

    # Count total
    count_stmt = select(func.count()).select_from(stmt.subquery())
    total_result = await db.execute(count_stmt)
    total = total_result.scalar() or 0

    # Pagination
    offset = (page - 1) * page_size
    stmt = stmt.offset(offset).limit(page_size)

    # Execute
    result = await db.execute(stmt)
    jobs = result.scalars().all()

    return JobSearchResponse(
        jobs=jobs,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size,
    )


@router.get("/{job_id}", response_model=JobResponse)
async def get_job(
    job_id: str,
    candidate: Optional[Candidate] = Depends(get_optional_candidate),
    db: AsyncSession = Depends(get_db),
):
    """Get job by ID."""
    result = await db.execute(
        select(Job).where(Job.id == job_id, Job.is_active == True)
    )
    job = result.scalar_one_or_none()
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found",
        )
    return job


@router.get("/{job_id}/analysis", response_model=JobAnalysisResponse)
async def get_job_analysis(
    job_id: str,
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """Get AI analysis for a job."""
    # Verify job exists
    job_result = await db.execute(
        select(Job).where(Job.id == job_id, Job.is_active == True)
    )
    if not job_result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found",
        )

    result = await db.execute(
        select(JobAnalysis).where(JobAnalysis.job_id == job_id)
    )
    analysis = result.scalar_one_or_none()
    if not analysis:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job analysis not found. Run analysis first.",
        )
    return analysis


# ============================================================
# Job Discovery (Admin/Automation)
# ============================================================

@router.post("/discover", status_code=status.HTTP_202_ACCEPTED)
async def trigger_job_discovery(
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """Trigger job discovery for current user's preferences."""
    # This would trigger a background task
    # For now, return acceptance
    return {"message": "Job discovery triggered", "status": "accepted"}


@router.get("/sources/list")
async def list_job_sources(
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """List configured job sources."""
    from app.models.job_source import JobSource
    result = await db.execute(
        select(JobSource).where(JobSource.is_active == True)
    )
    return result.scalars().all()
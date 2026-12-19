"""Applications API routes."""

from datetime import datetime
from typing import List, Optional
from uuid import UUID

from app.models.candidate import Candidate
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload

from app.api.deps import get_current_candidate, get_db
from app.models.application import Application, ApplicationTimeline
from app.models.resume import Resume
from app.models.job import Job
from app.schemas.application import (
    ApplicationCreate,
    ApplicationUpdate,
    ApplicationResponse,
    ApplicationWithDetails,
    ApplicationTimelineResponse,
    ApplicationSubmitRequest,
)

router = APIRouter(prefix="/applications", tags=["Applications"])


# ============================================================
# Application CRUD
# ============================================================

@router.get("", response_model=List[ApplicationResponse])
async def list_applications(
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
    status_filter: Optional[str] = None,
):
    """List all applications for current candidate."""
    stmt = select(Application).where(Application.candidate_id == candidate.id)

    if status_filter:
        stmt = stmt.where(Application.status == status_filter)

    stmt = stmt.order_by(Application.created_at.desc())

    result = await db.execute(stmt)
    return result.scalars().all()


@router.post("", response_model=ApplicationResponse, status_code=status.HTTP_201_CREATED)
async def create_application(
    app_data: ApplicationCreate,
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """Create a new application (draft)."""
    # Verify job exists
    job_result = await db.execute(
        select(Job).where(Job.id == app_data.job_id, Job.is_active == True)
    )
    if not job_result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found",
        )

    # Verify resume belongs to candidate
    resume_result = await db.execute(
        select(Resume).where(Resume.id == app_data.resume_id, Resume.candidate_id == candidate.id)
    )
    if not resume_result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found",
        )

    # Check for existing application
    existing = await db.execute(
        select(Application).where(
            Application.candidate_id == candidate.id,
            Application.job_id == app_data.job_id,
        )
    )
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Application already exists for this job",
        )

    application = Application(
        candidate_id=candidate.id,
        **app_data.model_dump(),
    )
    db.add(application)
    await db.commit()
    await db.refresh(application)
    return application


@router.get("/{application_id}", response_model=ApplicationWithDetails)
async def get_application(
    application_id: str,
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """Get application with details."""
    result = await db.execute(
        select(Application)
        .where(Application.id == application_id, Application.candidate_id == candidate.id)
        .options(
            selectinload(Application.job),
            selectinload(Application.resume),
            selectinload(Application.timeline),
        )
    )
    application = result.scalar_one_or_none()
    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found",
        )
    return application


@router.patch("/{application_id}", response_model=ApplicationResponse)
async def update_application(
    application_id: str,
    app_data: ApplicationUpdate,
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """Update an application."""
    result = await db.execute(
        select(Application).where(
            Application.id == application_id,
            Application.candidate_id == candidate.id,
        )
    )
    application = result.scalar_one_or_none()
    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found",
        )

    # Don't allow updates to submitted applications
    if application.status in ["submitted", "under_review", "interview_scheduled", "interview_completed", "offer_received", "offer_accepted"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot update submitted application",
        )

    old_status = application.status
    for field, value in app_data.model_dump(exclude_unset=True).items():
        setattr(application, field, value)

    # Track status change
    if "status" in app_data.model_dump(exclude_unset=True) and app_data.status != old_status:
        timeline = ApplicationTimeline(
            application_id=application.id,
            status=app_data.status,
            changed_by="user",
        )
        db.add(timeline)

    await db.commit()
    await db.refresh(application)
    return application


@router.delete("/{application_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_application(
    application_id: str,
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """Delete a draft application."""
    result = await db.execute(
        select(Application).where(
            Application.id == application_id,
            Application.candidate_id == candidate.id,
        )
    )
    application = result.scalar_one_or_none()
    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found",
        )

    if application.status != "draft":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Can only delete draft applications",
        )

    await db.delete(application)
    await db.commit()


# ============================================================
# Application Submission
# ============================================================

@router.post("/{application_id}/submit", response_model=ApplicationResponse)
async def submit_application(
    application_id: str,
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """Submit an application (requires approval workflow)."""
    result = await db.execute(
        select(Application)
        .where(Application.id == application_id, Application.candidate_id == candidate.id)
        .options(selectinload(Application.job))
    )
    application = result.scalar_one_or_none()
    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found",
        )

    if application.status not in ["draft", "approved"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Application must be in draft or approved status to submit",
        )

    # Update status
    old_status = application.status
    application.status = "submitting"
    application.submitted_at = datetime.now()

    # Add timeline entry
    timeline = ApplicationTimeline(
        application_id=application.id,
        status="submitting",
        changed_by="user",
    )
    db.add(timeline)

    await db.commit()
    await db.refresh(application)

    # TODO: Trigger actual submission via automation agent
    # For now, mark as submitted
    application.status = "submitted"
    timeline = ApplicationTimeline(
        application_id=application.id,
        status="submitted",
        changed_by="system",
    )
    db.add(timeline)

    await db.commit()
    await db.refresh(application)
    return application


@router.post("/{application_id}/approve", response_model=ApplicationResponse)
async def approve_application(
    application_id: str,
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """Approve an application for submission."""
    result = await db.execute(
        select(Application).where(
            Application.id == application_id,
            Application.candidate_id == candidate.id,
        )
    )
    application = result.scalar_one_or_none()
    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found",
        )

    if application.status != "pending_approval":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Application must be pending approval",
        )

    application.status = "approved"
    timeline = ApplicationTimeline(
        application_id=application.id,
        status="approved",
        changed_by="user",
    )
    db.add(timeline)

    await db.commit()
    await db.refresh(application)
    return application


# ============================================================
# Application Timeline
# ============================================================

@router.get("/{application_id}/timeline", response_model=List[ApplicationTimelineResponse])
async def get_application_timeline(
    application_id: str,
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """Get application status timeline."""
    # Verify application ownership
    app_result = await db.execute(
        select(Application).where(
            Application.id == application_id,
            Application.candidate_id == candidate.id,
        )
    )
    if not app_result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found",
        )

    result = await db.execute(
        select(ApplicationTimeline)
        .where(ApplicationTimeline.application_id == application_id)
        .order_by(ApplicationTimeline.created_at)
    )
    return result.scalars().all()
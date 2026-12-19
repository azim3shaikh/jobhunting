"""Resume API routes."""

from app.models.candidate import Candidate
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload

from app.api.deps import get_current_candidate, get_db
from app.models.resume import Resume, ResumeSection
from app.schemas.resume import (
    ResumeCreate,
    ResumeUpdate,
    ResumeResponse,
    ResumeWithSections,
    ResumeSectionCreate,
    ResumeSectionUpdate,
    ResumeSectionResponse,
)

router = APIRouter(prefix="/resumes", tags=["Resumes"])


# ============================================================
# Resumes
# ============================================================

@router.get("", response_model=list[ResumeResponse])
async def list_resumes(
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """List all resumes for current candidate."""
    result = await db.execute(
        select(Resume)
        .where(Resume.candidate_id == candidate.id)
        .order_by(Resume.is_master.desc(), Resume.updated_at.desc())
    )
    return result.scalars().all()


@router.post("", response_model=ResumeResponse, status_code=status.HTTP_201_CREATED)
async def create_resume(
    resume_data: ResumeCreate,
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """Create a new resume."""
    # If this is master, unset any existing master
    if resume_data.is_master:
        await db.execute(
            Resume.__table__.update()
            .where(Resume.candidate_id == candidate.id)
            .values(is_master=False)
        )

    resume = Resume(candidate_id=candidate.id, **resume_data.model_dump())
    db.add(resume)
    await db.commit()
    await db.refresh(resume)
    return resume


@router.get("/{resume_id}", response_model=ResumeWithSections)
async def get_resume(
    resume_id: str,
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """Get resume with sections."""
    result = await db.execute(
        select(Resume)
        .where(Resume.id == resume_id, Resume.candidate_id == candidate.id)
        .options(selectinload(Resume.sections))
    )
    resume = result.scalar_one_or_none()
    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found",
        )
    return resume


@router.patch("/{resume_id}", response_model=ResumeResponse)
async def update_resume(
    resume_id: str,
    resume_data: ResumeUpdate,
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """Update a resume."""
    result = await db.execute(
        select(Resume).where(Resume.id == resume_id, Resume.candidate_id == candidate.id)
    )
    resume = result.scalar_one_or_none()
    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found",
        )

    # If setting as master, unset other masters
    if resume_data.is_master and not resume.is_master:
        await db.execute(
            Resume.__table__.update()
            .where(Resume.candidate_id == candidate.id, Resume.id != resume_id)
            .values(is_master=False)
        )

    for field, value in resume_data.model_dump(exclude_unset=True).items():
        setattr(resume, field, value)

    await db.commit()
    await db.refresh(resume)
    return resume


@router.delete("/{resume_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_resume(
    resume_id: str,
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """Delete a resume."""
    result = await db.execute(
        select(Resume).where(Resume.id == resume_id, Resume.candidate_id == candidate.id)
    )
    resume = result.scalar_one_or_none()
    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found",
        )

    if resume.is_master:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete master resume. Set another resume as master first.",
        )

    await db.delete(resume)
    await db.commit()


@router.post("/{resume_id}/set-master", response_model=ResumeResponse)
async def set_master_resume(
    resume_id: str,
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """Set a resume as the master resume."""
    result = await db.execute(
        select(Resume).where(Resume.id == resume_id, Resume.candidate_id == candidate.id)
    )
    resume = result.scalar_one_or_none()
    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found",
        )

    # Unset current master
    await db.execute(
        Resume.__table__.update()
        .where(Resume.candidate_id == candidate.id)
        .values(is_master=False)
    )

    # Set new master
    resume.is_master = True
    resume.version += 1

    await db.commit()
    await db.refresh(resume)
    return resume


# ============================================================
# Resume Sections
# ============================================================

@router.get("/{resume_id}/sections", response_model=list[ResumeSectionResponse])
async def list_sections(
    resume_id: str,
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """List sections for a resume."""
    # Verify resume ownership
    resume_result = await db.execute(
        select(Resume).where(Resume.id == resume_id, Resume.candidate_id == candidate.id)
    )
    if not resume_result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found",
        )

    result = await db.execute(
        select(ResumeSection)
        .where(ResumeSection.resume_id == resume_id)
        .order_by(ResumeSection.display_order)
    )
    return result.scalars().all()


@router.post("/{resume_id}/sections", response_model=ResumeSectionResponse, status_code=status.HTTP_201_CREATED)
async def create_section(
    resume_id: str,
    section_data: ResumeSectionCreate,
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """Add a section to a resume."""
    # Verify resume ownership
    resume_result = await db.execute(
        select(Resume).where(Resume.id == resume_id, Resume.candidate_id == candidate.id)
    )
    if not resume_result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found",
        )

    section = ResumeSection(resume_id=resume_id, **section_data.model_dump())
    db.add(section)
    await db.commit()
    await db.refresh(section)
    return section


@router.patch("/{resume_id}/sections/{section_id}", response_model=ResumeSectionResponse)
async def update_section(
    resume_id: str,
    section_id: str,
    section_data: ResumeSectionUpdate,
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """Update a resume section."""
    # Verify resume ownership
    resume_result = await db.execute(
        select(Resume).where(Resume.id == resume_id, Resume.candidate_id == candidate.id)
    )
    if not resume_result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found",
        )

    result = await db.execute(
        select(ResumeSection).where(
            ResumeSection.id == section_id,
            ResumeSection.resume_id == resume_id,
        )
    )
    section = result.scalar_one_or_none()
    if not section:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Section not found",
        )

    for field, value in section_data.model_dump(exclude_unset=True).items():
        setattr(section, field, value)

    await db.commit()
    await db.refresh(section)
    return section


@router.delete("/{resume_id}/sections/{section_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_section(
    resume_id: str,
    section_id: str,
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """Delete a resume section."""
    # Verify resume ownership
    resume_result = await db.execute(
        select(Resume).where(Resume.id == resume_id, Resume.candidate_id == candidate.id)
    )
    if not resume_result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found",
        )

    result = await db.execute(
        select(ResumeSection).where(
            ResumeSection.id == section_id,
            ResumeSection.resume_id == resume_id,
        )
    )
    section = result.scalar_one_or_none()
    if not section:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Section not found",
        )

    await db.delete(section)
    await db.commit()
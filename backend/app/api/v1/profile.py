"""Candidate Profile API routes."""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload

from app.api.deps import get_current_candidate, get_db
from app.models.candidate import (
    Candidate,
    CandidateSkill,
    CandidateExperience,
    CandidateEducation,
    CandidateCertification,
    CandidateProject,
)
from app.schemas.candidate import (
    CandidateCreate,
    CandidateUpdate,
    CandidateResponse,
    CandidateSkillCreate,
    CandidateSkillUpdate,
    CandidateSkillResponse,
    CandidateExperienceCreate,
    CandidateExperienceUpdate,
    CandidateExperienceResponse,
    CandidateEducationCreate,
    CandidateEducationUpdate,
    CandidateEducationResponse,
    CandidateCertificationCreate,
    CandidateCertificationUpdate,
    CandidateCertificationResponse,
    CandidateProjectCreate,
    CandidateProjectUpdate,
    CandidateProjectResponse,
)

router = APIRouter(prefix="/profile", tags=["Candidate Profile"])


# ============================================================
# Main Profile
# ============================================================

@router.get("", response_model=CandidateResponse)
async def get_profile(
    candidate: Candidate = Depends(get_current_candidate),
):
    """Get current user's profile."""
    return candidate


@router.post("", response_model=CandidateResponse, status_code=status.HTTP_201_CREATED)
async def create_profile(
    profile_data: CandidateCreate,
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """Create or update profile (upsert)."""
    # Update existing profile
    for field, value in profile_data.model_dump(exclude_unset=True).items():
        setattr(candidate, field, value)

    await db.commit()
    await db.refresh(candidate)
    return candidate


@router.patch("", response_model=CandidateResponse)
async def update_profile(
    profile_data: CandidateUpdate,
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """Update profile."""
    for field, value in profile_data.model_dump(exclude_unset=True).items():
        setattr(candidate, field, value)

    await db.commit()
    await db.refresh(candidate)
    return candidate


# ============================================================
# Skills
# ============================================================

@router.get("/skills", response_model=list[CandidateSkillResponse])
async def list_skills(
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
    category: str | None = Query(None),
):
    """List candidate skills."""
    query = select(CandidateSkill).where(CandidateSkill.candidate_id == candidate.id)
    if category:
        query = query.where(CandidateSkill.category == category)
    query = query.order_by(CandidateSkill.skill_name)

    result = await db.execute(query)
    return result.scalars().all()


@router.post("/skills", response_model=CandidateSkillResponse, status_code=status.HTTP_201_CREATED)
async def create_skill(
    skill_data: CandidateSkillCreate,
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """Add a skill."""
    # Check for duplicate
    existing = await db.execute(
        select(CandidateSkill).where(
            CandidateSkill.candidate_id == candidate.id,
            CandidateSkill.skill_name == skill_data.skill_name,
        )
    )
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Skill already exists",
        )

    skill = CandidateSkill(candidate_id=candidate.id, **skill_data.model_dump())
    db.add(skill)
    await db.commit()
    await db.refresh(skill)
    return skill


@router.patch("/skills/{skill_id}", response_model=CandidateSkillResponse)
async def update_skill(
    skill_id: str,
    skill_data: CandidateSkillUpdate,
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """Update a skill."""
    result = await db.execute(
        select(CandidateSkill).where(
            CandidateSkill.id == skill_id,
            CandidateSkill.candidate_id == candidate.id,
        )
    )
    skill = result.scalar_one_or_none()
    if not skill:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Skill not found",
        )

    for field, value in skill_data.model_dump(exclude_unset=True).items():
        setattr(skill, field, value)

    await db.commit()
    await db.refresh(skill)
    return skill


@router.delete("/skills/{skill_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_skill(
    skill_id: str,
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """Delete a skill."""
    result = await db.execute(
        select(CandidateSkill).where(
            CandidateSkill.id == skill_id,
            CandidateSkill.candidate_id == candidate.id,
        )
    )
    skill = result.scalar_one_or_none()
    if not skill:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Skill not found",
        )

    await db.delete(skill)
    await db.commit()


# ============================================================
# Experience
# ============================================================

@router.get("/experience", response_model=list[CandidateExperienceResponse])
async def list_experience(
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """List work experience."""
    result = await db.execute(
        select(CandidateExperience)
        .where(CandidateExperience.candidate_id == candidate.id)
        .order_by(CandidateExperience.display_order, CandidateExperience.start_date.desc())
    )
    return result.scalars().all()


@router.post("/experience", response_model=CandidateExperienceResponse, status_code=status.HTTP_201_CREATED)
async def create_experience(
    exp_data: CandidateExperienceCreate,
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """Add work experience."""
    exp = CandidateExperience(candidate_id=candidate.id, **exp_data.model_dump())
    db.add(exp)
    await db.commit()
    await db.refresh(exp)
    return exp


@router.patch("/experience/{exp_id}", response_model=CandidateExperienceResponse)
async def update_experience(
    exp_id: str,
    exp_data: CandidateExperienceUpdate,
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """Update work experience."""
    result = await db.execute(
        select(CandidateExperience).where(
            CandidateExperience.id == exp_id,
            CandidateExperience.candidate_id == candidate.id,
        )
    )
    exp = result.scalar_one_or_none()
    if not exp:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Experience not found",
        )

    for field, value in exp_data.model_dump(exclude_unset=True).items():
        setattr(exp, field, value)

    await db.commit()
    await db.refresh(exp)
    return exp


@router.delete("/experience/{exp_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_experience(
    exp_id: str,
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """Delete work experience."""
    result = await db.execute(
        select(CandidateExperience).where(
            CandidateExperience.id == exp_id,
            CandidateExperience.candidate_id == candidate.id,
        )
    )
    exp = result.scalar_one_or_none()
    if not exp:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Experience not found",
        )

    await db.delete(exp)
    await db.commit()


# ============================================================
# Education
# ============================================================

@router.get("/education", response_model=list[CandidateEducationResponse])
async def list_education(
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """List education."""
    result = await db.execute(
        select(CandidateEducation)
        .where(CandidateEducation.candidate_id == candidate.id)
        .order_by(CandidateEducation.display_order, CandidateEducation.end_date.desc().nullslast())
    )
    return result.scalars().all()


@router.post("/education", response_model=CandidateEducationResponse, status_code=status.HTTP_201_CREATED)
async def create_education(
    edu_data: CandidateEducationCreate,
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """Add education."""
    edu = CandidateEducation(candidate_id=candidate.id, **edu_data.model_dump())
    db.add(edu)
    await db.commit()
    await db.refresh(edu)
    return edu


@router.patch("/education/{edu_id}", response_model=CandidateEducationResponse)
async def update_education(
    edu_id: str,
    edu_data: CandidateEducationUpdate,
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """Update education."""
    result = await db.execute(
        select(CandidateEducation).where(
            CandidateEducation.id == edu_id,
            CandidateEducation.candidate_id == candidate.id,
        )
    )
    edu = result.scalar_one_or_none()
    if not edu:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Education not found",
        )

    for field, value in edu_data.model_dump(exclude_unset=True).items():
        setattr(edu, field, value)

    await db.commit()
    await db.refresh(edu)
    return edu


@router.delete("/education/{edu_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_education(
    edu_id: str,
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """Delete education."""
    result = await db.execute(
        select(CandidateEducation).where(
            CandidateEducation.id == edu_id,
            CandidateEducation.candidate_id == candidate.id,
        )
    )
    edu = result.scalar_one_or_none()
    if not edu:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Education not found",
        )

    await db.delete(edu)
    await db.commit()


# ============================================================
# Certifications
# ============================================================

@router.get("/certifications", response_model=list[CandidateCertificationResponse])
async def list_certifications(
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """List certifications."""
    result = await db.execute(
        select(CandidateCertification)
        .where(CandidateCertification.candidate_id == candidate.id)
        .order_by(CandidateCertification.display_order, CandidateCertification.issue_date.desc().nullslast())
    )
    return result.scalars().all()


@router.post("/certifications", response_model=CandidateCertificationResponse, status_code=status.HTTP_201_CREATED)
async def create_certification(
    cert_data: CandidateCertificationCreate,
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """Add certification."""
    cert = CandidateCertification(candidate_id=candidate.id, **cert_data.model_dump())
    db.add(cert)
    await db.commit()
    await db.refresh(cert)
    return cert


@router.patch("/certifications/{cert_id}", response_model=CandidateCertificationResponse)
async def update_certification(
    cert_id: str,
    cert_data: CandidateCertificationUpdate,
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """Update certification."""
    result = await db.execute(
        select(CandidateCertification).where(
            CandidateCertification.id == cert_id,
            CandidateCertification.candidate_id == candidate.id,
        )
    )
    cert = result.scalar_one_or_none()
    if not cert:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Certification not found",
        )

    for field, value in cert_data.model_dump(exclude_unset=True).items():
        setattr(cert, field, value)

    await db.commit()
    await db.refresh(cert)
    return cert


@router.delete("/certifications/{cert_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_certification(
    cert_id: str,
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """Delete certification."""
    result = await db.execute(
        select(CandidateCertification).where(
            CandidateCertification.id == cert_id,
            CandidateCertification.candidate_id == candidate.id,
        )
    )
    cert = result.scalar_one_or_none()
    if not cert:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Certification not found",
        )

    await db.delete(cert)
    await db.commit()


# ============================================================
# Projects
# ============================================================

@router.get("/projects", response_model=list[CandidateProjectResponse])
async def list_projects(
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """List projects."""
    result = await db.execute(
        select(CandidateProject)
        .where(CandidateProject.candidate_id == candidate.id)
        .order_by(CandidateProject.display_order, CandidateProject.end_date.desc().nullslast())
    )
    return result.scalars().all()


@router.post("/projects", response_model=CandidateProjectResponse, status_code=status.HTTP_201_CREATED)
async def create_project(
    proj_data: CandidateProjectCreate,
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """Add project."""
    proj = CandidateProject(candidate_id=candidate.id, **proj_data.model_dump())
    db.add(proj)
    await db.commit()
    await db.refresh(proj)
    return proj


@router.patch("/projects/{proj_id}", response_model=CandidateProjectResponse)
async def update_project(
    proj_id: str,
    proj_data: CandidateProjectUpdate,
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """Update project."""
    result = await db.execute(
        select(CandidateProject).where(
            CandidateProject.id == proj_id,
            CandidateProject.candidate_id == candidate.id,
        )
    )
    proj = result.scalar_one_or_none()
    if not proj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found",
        )

    for field, value in proj_data.model_dump(exclude_unset=True).items():
        setattr(proj, field, value)

    await db.commit()
    await db.refresh(proj)
    return proj


@router.delete("/projects/{proj_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_project(
    proj_id: str,
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """Delete project."""
    result = await db.execute(
        select(CandidateProject).where(
            CandidateProject.id == proj_id,
            CandidateProject.candidate_id == candidate.id,
        )
    )
    proj = result.scalar_one_or_none()
    if not proj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found",
        )

    await db.delete(proj)
    await db.commit()
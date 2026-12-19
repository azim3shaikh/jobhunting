"""Resume schemas."""

from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, Field, ConfigDict


# ============================================================
# Resume
# ============================================================

class ResumeBase(BaseModel):
    """Base resume fields."""
    title: str = Field(..., min_length=1, max_length=255)
    is_master: bool = False
    content: dict = Field(default_factory=dict, description="Structured resume content")
    version: int = 1


class ResumeCreate(ResumeBase):
    """Create resume."""
    pass


class ResumeUpdate(BaseModel):
    """Update resume."""
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    is_master: Optional[bool] = None
    content: Optional[dict] = None
    version: Optional[int] = None
    latex_source: Optional[str] = None


class ResumeResponse(ResumeBase):
    """Resume response."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    candidate_id: UUID
    latex_source: Optional[str] = None
    pdf_url: Optional[str] = None
    ats_score: Optional[int] = None
    created_at: datetime
    updated_at: datetime


# ============================================================
# Resume Section
# ============================================================

class ResumeSectionBase(BaseModel):
    """Base resume section fields."""
    section_type: str = Field(..., pattern="^(summary|experience|education|skills|projects|certifications|custom)$")
    content: dict = Field(..., description="Structured section content")
    display_order: int = 0
    is_visible: bool = True


class ResumeSectionCreate(ResumeSectionBase):
    """Create resume section."""
    pass


class ResumeSectionUpdate(BaseModel):
    """Update resume section."""
    section_type: Optional[str] = Field(None, pattern="^(summary|experience|education|skills|projects|certifications|custom)$")
    content: Optional[dict] = None
    display_order: Optional[int] = None
    is_visible: Optional[bool] = None


class ResumeSectionResponse(ResumeSectionBase):
    """Resume section response."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    resume_id: UUID
    created_at: datetime
    updated_at: datetime


# ============================================================
# Resume with Sections
# ============================================================

class ResumeWithSections(ResumeResponse):
    """Resume with nested sections."""
    sections: List[ResumeSectionResponse] = []
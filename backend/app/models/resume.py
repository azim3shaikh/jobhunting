"""Resume models."""

from datetime import datetime
from typing import List, Optional
from uuid import UUID, uuid4

from sqlalchemy import text

from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Resume(Base):
    """Resume/CV document."""

    __tablename__ = "resumes"

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    candidate_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("candidates.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    is_master: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    content: Mapped[dict] = mapped_column(JSONB, nullable=False)  # Structured resume data
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    latex_source: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    pdf_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    ats_score: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    # Relationships
    candidate: Mapped["Candidate"] = relationship(back_populates="resumes")
    sections: Mapped[List["ResumeSection"]] = relationship(back_populates="resume", cascade="all, delete-orphan")
    applications: Mapped[List["Application"]] = relationship(back_populates="resume")

    __table_args__ = (
        # Only one master resume per candidate (partial unique index)
        Index(
            "uq_master_resume",
            "candidate_id",
            unique=True,
            postgresql_where=text("is_master = true"),
        ),
        Index("ix_resumes_candidate_master", "candidate_id", "is_master"),
    )

    def __repr__(self) -> str:
        return f"<Resume(id={self.id}, candidate_id={self.candidate_id}, title={self.title}, master={self.is_master})>"


class ResumeSection(Base):
    """Individual sections of a resume."""

    __tablename__ = "resume_sections"

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    resume_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("resumes.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    section_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )  # summary, experience, education, skills, projects, certifications, custom
    content: Mapped[dict] = mapped_column(JSONB, nullable=False)  # Structured section content
    display_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    is_visible: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    # Relationships
    resume: Mapped["Resume"] = relationship(back_populates="sections")

    def __repr__(self) -> str:
        return f"<ResumeSection(resume_id={self.resume_id}, type={self.section_type}, order={self.display_order})>"
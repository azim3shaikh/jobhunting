"""Job models."""

from datetime import datetime
from typing import List, Optional
from uuid import UUID, uuid4

from pgvector.sqlalchemy import Vector
from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import ARRAY, JSONB, UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Job(Base):
    """Job posting from various sources."""

    __tablename__ = "jobs"

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    source: Mapped[str] = mapped_column(String(50), nullable=False, index=True)  # linkedin, indeed, company_api, manual
    source_url: Mapped[str] = mapped_column(String(1000), nullable=False)
    source_job_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, index=True)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    company: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    location: Mapped[Optional[str]] = mapped_column(String(500), nullable=True, index=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    description_html: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    posted_date: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True, index=True)
    scraped_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    expires_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False, index=True)
    employment_type: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    experience_level: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    salary_min: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    salary_max: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    salary_currency: Mapped[Optional[str]] = mapped_column(String(3), nullable=True)
    remote_policy: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)  # remote, hybrid, onsite, flexible
    visa_sponsorship: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)
    application_url: Mapped[Optional[str]] = mapped_column(String(1000), nullable=True)
    company_logo_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    company_size: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    industry: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    # Relationships
    analysis: Mapped[Optional["JobAnalysis"]] = relationship(back_populates="job", cascade="all, delete-orphan", uselist=False)
    matches: Mapped[List["JobMatch"]] = relationship(back_populates="job", cascade="all, delete-orphan")
    shortlist_entries: Mapped[List["Shortlist"]] = relationship(back_populates="job", cascade="all, delete-orphan")
    applications: Mapped[List["Application"]] = relationship(back_populates="job", cascade="all, delete-orphan")

    __table_args__ = (
        UniqueConstraint("source", "source_job_id", name="uq_job_source_id"),
        Index("ix_jobs_active_posted", "is_active", "posted_date"),
        Index(
            "ix_jobs_search",
            text("to_tsvector('english', coalesce(title, '') || ' ' || coalesce(company, '') || ' ' || coalesce(description, ''))"),
            postgresql_using="gin",
        ),
    )

    def __repr__(self) -> str:
        return f"<Job(id={self.id}, title={self.title[:50]}, company={self.company}, source={self.source})>"


class JobAnalysis(Base):
    """AI-analyzed job data with embeddings."""

    __tablename__ = "job_analysis"

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    job_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("jobs.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )
    title: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    company: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    location: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    employment_type: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    experience_level: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    salary_min: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    salary_max: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    salary_currency: Mapped[Optional[str]] = mapped_column(String(3), nullable=True)
    remote_policy: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    visa_sponsorship: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)
    required_skills: Mapped[Optional[list]] = mapped_column(JSONB, nullable=True)  # [{name, importance, evidence}]
    preferred_skills: Mapped[Optional[list]] = mapped_column(JSONB, nullable=True)
    nice_to_have_skills: Mapped[Optional[list]] = mapped_column(JSONB, nullable=True)
    responsibilities: Mapped[Optional[list]] = mapped_column(JSONB, nullable=True)
    benefits: Mapped[Optional[list]] = mapped_column(JSONB, nullable=True)
    culture_signals: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    keywords: Mapped[List[str]] = mapped_column(ARRAY(Text), default=list, nullable=False)
    embedding: Mapped[Optional[list]] = mapped_column(Vector(768), nullable=True)  # pgvector
    analyzed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    model_version: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    confidence_score: Mapped[Optional[float]] = mapped_column(nullable=True)
    raw_response: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)

    # Relationships
    job: Mapped["Job"] = relationship(back_populates="analysis")

    __table_args__ = (
        Index("ix_job_analysis_embedding", "embedding", postgresql_using="ivfflat", postgresql_with={"lists": 100}, postgresql_ops={"embedding": "vector_cosine_ops"}),
    )

    def __repr__(self) -> str:
        return f"<JobAnalysis(job_id={self.job_id}, model={self.model_version})>"
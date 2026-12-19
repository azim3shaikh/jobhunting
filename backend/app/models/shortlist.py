"""Shortlist model."""

from datetime import datetime
from typing import Optional
from uuid import UUID, uuid4

from sqlalchemy import (
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Shortlist(Base):
    """User's shortlisted jobs."""

    __tablename__ = "shortlist"

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    candidate_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("candidates.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    job_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("jobs.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    match_score: Mapped[Optional[float]] = mapped_column(nullable=True)
    priority: Mapped[int] = mapped_column(Integer, default=0, nullable=False)  # Higher = more important
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    added_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    reviewed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    removed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    removal_reason: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    # Relationships
    candidate: Mapped["Candidate"] = relationship(back_populates="shortlist")
    job: Mapped["Job"] = relationship(back_populates="shortlist_entries")

    __table_args__ = (
        UniqueConstraint("candidate_id", "job_id", name="uq_shortlist_candidate_job"),
        Index("ix_shortlist_candidate_priority", "candidate_id", "priority"),
    )

    def __repr__(self) -> str:
        return f"<Shortlist(candidate_id={self.candidate_id}, job_id={self.job_id}, priority={self.priority})>"
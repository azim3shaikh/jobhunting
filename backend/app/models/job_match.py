"""Job Match model."""

from datetime import datetime
from typing import Optional
from uuid import UUID, uuid4

from sqlalchemy import (
    DateTime,
    ForeignKey,
    Index,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class JobMatch(Base):
    """Job-candidate match with AI-generated scoring."""

    __tablename__ = "job_matches"

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    job_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("jobs.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    candidate_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("candidates.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    match_score: Mapped[float] = mapped_column(nullable=False)  # 0.00-100.00
    match_details: Mapped[dict] = mapped_column(JSONB, nullable=False)  # Detailed scoring breakdown
    skill_gaps: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    strengths: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    status: Mapped[str] = mapped_column(
        String(20),
        default="new",
        nullable=False,
    )  # new, reviewed, shortlisted, applied, rejected, archived
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    reviewed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    job: Mapped["Job"] = relationship(back_populates="matches")
    candidate: Mapped["Candidate"] = relationship(back_populates="job_matches")

    __table_args__ = (
        UniqueConstraint("job_id", "candidate_id", name="uq_job_candidate_match"),
        Index("ix_job_matches_candidate_status", "candidate_id", "status"),
        Index("ix_job_matches_candidate_score", "candidate_id", "match_score"),
    )

    def __repr__(self) -> str:
        return f"<JobMatch(job_id={self.job_id}, candidate_id={self.candidate_id}, score={self.match_score}, status={self.status})>"
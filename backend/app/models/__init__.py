"""Models package - SQLAlchemy models."""

from app.models.candidate import (
    Candidate,
    CandidateSkill,
    CandidateExperience,
    CandidateEducation,
    CandidateCertification,
    CandidateProject,
)
from app.models.resume import Resume, ResumeSection
from app.models.job import Job, JobAnalysis
from app.models.job_match import JobMatch
from app.models.shortlist import Shortlist
from app.models.application import Application, ApplicationTimeline
from app.models.job_source import JobSource
from app.models.notification import Notification
from app.models.audit_log import AuditLog

__all__ = [
    # Candidate
    "Candidate",
    "CandidateSkill",
    "CandidateExperience",
    "CandidateEducation",
    "CandidateCertification",
    "CandidateProject",
    # Resume
    "Resume",
    "ResumeSection",
    # Job
    "Job",
    "JobAnalysis",
    # Job Match
    "JobMatch",
    # Shortlist
    "Shortlist",
    # Application
    "Application",
    "ApplicationTimeline",
    # System
    "JobSource",
    "Notification",
    "AuditLog",
]
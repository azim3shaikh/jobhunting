"""Schemas package - Pydantic models for API."""

from app.schemas.auth import (
    Token,
    TokenPair,
    UserRegister,
    UserLogin,
    RefreshTokenRequest,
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
from app.schemas.resume import (
    ResumeCreate,
    ResumeUpdate,
    ResumeResponse,
    ResumeSectionCreate,
    ResumeSectionUpdate,
    ResumeSectionResponse,
)
from app.schemas.job import (
    JobCreate,
    JobUpdate,
    JobResponse,
    JobSearchParams,
    JobAnalysisResponse,
)
from app.schemas.job_match import (
    JobMatchResponse,
    MatchRequest,
)
from app.schemas.shortlist import (
    ShortlistCreate,
    ShortlistUpdate,
    ShortlistResponse,
)
from app.schemas.application import (
    ApplicationCreate,
    ApplicationUpdate,
    ApplicationResponse,
    ApplicationTimelineResponse,
    ApplicationSubmitRequest,
)
from app.schemas.analytics import (
    AnalyticsOverview,
    JobsDiscoveredStats,
    MatchDistribution,
    ApplicationFunnel,
    SkillsDemand,
    SourceEffectiveness,
)
from app.schemas.notification import (
    NotificationResponse,
    NotificationMarkRead,
)

__all__ = [
    # Auth
    "Token",
    "TokenPair",
    "UserRegister",
    "UserLogin",
    "RefreshTokenRequest",
    # Candidate
    "CandidateCreate",
    "CandidateUpdate",
    "CandidateResponse",
    "CandidateSkillCreate",
    "CandidateSkillUpdate",
    "CandidateSkillResponse",
    "CandidateExperienceCreate",
    "CandidateExperienceUpdate",
    "CandidateExperienceResponse",
    "CandidateEducationCreate",
    "CandidateEducationUpdate",
    "CandidateEducationResponse",
    "CandidateCertificationCreate",
    "CandidateCertificationUpdate",
    "CandidateCertificationResponse",
    "CandidateProjectCreate",
    "CandidateProjectUpdate",
    "CandidateProjectResponse",
    # Resume
    "ResumeCreate",
    "ResumeUpdate",
    "ResumeResponse",
    "ResumeSectionCreate",
    "ResumeSectionUpdate",
    "ResumeSectionResponse",
    # Job
    "JobCreate",
    "JobUpdate",
    "JobResponse",
    "JobSearchParams",
    "JobAnalysisResponse",
    # Job Match
    "JobMatchResponse",
    "MatchRequest",
    # Shortlist
    "ShortlistCreate",
    "ShortlistUpdate",
    "ShortlistResponse",
    # Application
    "ApplicationCreate",
    "ApplicationUpdate",
    "ApplicationResponse",
    "ApplicationTimelineResponse",
    "ApplicationSubmitRequest",
    # Analytics
    "AnalyticsOverview",
    "JobsDiscoveredStats",
    "MatchDistribution",
    "ApplicationFunnel",
    "SkillsDemand",
    "SourceEffectiveness",
    # Notification
    "NotificationResponse",
    "NotificationMarkRead",
]
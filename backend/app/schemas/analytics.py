"""Analytics schemas."""

from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, Field, ConfigDict


class AnalyticsOverview(BaseModel):
    """Dashboard overview statistics."""
    total_jobs_discovered: int
    total_matches: int
    avg_match_score: float
    shortlisted_jobs: int
    active_applications: int
    interviews_scheduled: int
    offers_received: int
    jobs_this_week: int
    matches_this_week: int
    applications_this_week: int


class JobsDiscoveredStats(BaseModel):
    """Jobs discovered over time."""
    date: datetime
    count: int
    sources: dict  # source -> count


class MatchDistribution(BaseModel):
    """Match score distribution."""
    range: str  # e.g., "0-20", "20-40", etc.
    count: int


class ApplicationFunnel(BaseModel):
    """Application funnel stages."""
    stage: str
    count: int
    percentage: float


class SkillsDemand(BaseModel):
    """Top skills in demand."""
    skill: str
    count: int
    avg_importance: float


class SourceEffectiveness(BaseModel):
    """Job source effectiveness."""
    source: str
    jobs_found: int
    matches_generated: int
    applications_submitted: int
    conversion_rate: float


class AnalyticsDashboard(BaseModel):
    """Complete dashboard data."""
    overview: AnalyticsOverview
    jobs_discovered: List[JobsDiscoveredStats]
    match_distribution: List[MatchDistribution]
    application_funnel: List[ApplicationFunnel]
    skills_demand: List[SkillsDemand]
    source_effectiveness: List[SourceEffectiveness]
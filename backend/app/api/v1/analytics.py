"""Analytics API routes."""

from datetime import datetime, timedelta
from typing import List
from uuid import UUID

from app.models.candidate import Candidate
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, text
from sqlalchemy.orm import selectinload

from app.api.deps import get_current_candidate, get_db
from app.models.job import Job
from app.models.job_match import JobMatch
from app.models.shortlist import Shortlist
from app.models.application import Application
from app.schemas.analytics import (
    AnalyticsOverview,
    JobsDiscoveredStats,
    MatchDistribution,
    ApplicationFunnel,
    SkillsDemand,
    SourceEffectiveness,
    AnalyticsDashboard,
)

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/overview", response_model=AnalyticsOverview)
async def get_overview(
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """Get dashboard overview statistics."""
    # Total jobs discovered (this week vs all time)
    now = datetime.now()
    week_ago = now - timedelta(days=7)

    # Jobs this week
    jobs_week_result = await db.execute(
        select(func.count(Job.id)).where(
            Job.scraped_at >= week_ago,
            Job.is_active == True,
        )
    )
    jobs_this_week = jobs_week_result.scalar() or 0

    # Total matches
    matches_result = await db.execute(
        select(func.count(JobMatch.id)).where(JobMatch.candidate_id == candidate.id)
    )
    total_matches = matches_result.scalar() or 0

    # Average match score
    avg_score_result = await db.execute(
        select(func.avg(JobMatch.match_score)).where(JobMatch.candidate_id == candidate.id)
    )
    avg_match_score = float(avg_score_result.scalar() or 0)

    # Matches this week
    matches_week_result = await db.execute(
        select(func.count(JobMatch.id)).where(
            JobMatch.candidate_id == candidate.id,
            JobMatch.created_at >= week_ago,
        )
    )
    matches_this_week = matches_week_result.scalar() or 0

    # Shortlisted jobs
    shortlist_result = await db.execute(
        select(func.count(Shortlist.id)).where(
            Shortlist.candidate_id == candidate.id,
            Shortlist.removed_at.is_(None),
        )
    )
    shortlisted_jobs = shortlist_result.scalar() or 0

    # Active applications
    active_statuses = ["pending_approval", "approved", "submitting", "submitted", "under_review", "interview_scheduled"]
    active_apps_result = await db.execute(
        select(func.count(Application.id)).where(
            Application.candidate_id == candidate.id,
            Application.status.in_(active_statuses),
        )
    )
    active_applications = active_apps_result.scalar() or 0

    # Interviews scheduled
    interviews_result = await db.execute(
        select(func.count(Application.id)).where(
            Application.candidate_id == candidate.id,
            Application.status == "interview_scheduled",
        )
    )
    interviews_scheduled = interviews_result.scalar() or 0

    # Offers received
    offers_result = await db.execute(
        select(func.count(Application.id)).where(
            Application.candidate_id == candidate.id,
            Application.status.in_(["offer_received", "offer_accepted"]),
        )
    )
    offers_received = offers_result.scalar() or 0

    # Applications this week
    apps_week_result = await db.execute(
        select(func.count(Application.id)).where(
            Application.candidate_id == candidate.id,
            Application.created_at >= week_ago,
        )
    )
    applications_this_week = apps_week_result.scalar() or 0

    # Total jobs discovered (all time)
    total_jobs_result = await db.execute(
        select(func.count(Job.id)).where(Job.is_active == True)
    )
    total_jobs_discovered = total_jobs_result.scalar() or 0

    return AnalyticsOverview(
        total_jobs_discovered=total_jobs_discovered,
        total_matches=total_matches,
        avg_match_score=round(avg_match_score, 2),
        shortlisted_jobs=shortlisted_jobs,
        active_applications=active_applications,
        interviews_scheduled=interviews_scheduled,
        offers_received=offers_received,
        jobs_this_week=jobs_this_week,
        matches_this_week=matches_this_week,
        applications_this_week=applications_this_week,
    )


@router.get("/jobs-discovered", response_model=List[JobsDiscoveredStats])
async def get_jobs_discovered(
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
    days: int = 30,
):
    """Get jobs discovered over time."""
    start_date = datetime.now() - timedelta(days=days)

    # Use raw SQL for date grouping
    query = text("""
        SELECT
            DATE(scraped_at) as date,
            COUNT(*) as count,
            json_object_agg(source, source_count) as sources
        FROM (
            SELECT
                scraped_at,
                source,
                COUNT(*) as source_count
            FROM jobs
            WHERE scraped_at >= :start_date
              AND is_active = true
            GROUP BY scraped_at, source
        ) sub
        GROUP BY DATE(scraped_at)
        ORDER BY DATE(scraped_at) DESC
    """)

    result = await db.execute(query, {"start_date": start_date})
    rows = result.mappings().all()

    return [
        JobsDiscoveredStats(
            date=row["date"],
            count=row["count"],
            sources=row["sources"] or {},
        )
        for row in rows
    ]


@router.get("/match-distribution", response_model=List[MatchDistribution])
async def get_match_distribution(
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """Get match score distribution."""
    ranges = [
        ("0-20", 0, 20),
        ("20-40", 20, 40),
        ("40-60", 40, 60),
        ("60-80", 60, 80),
        ("80-100", 80, 100),
    ]

    results = []
    for label, min_score, max_score in ranges:
        count_result = await db.execute(
            select(func.count(JobMatch.id)).where(
                JobMatch.candidate_id == candidate.id,
                JobMatch.match_score >= min_score,
                JobMatch.match_score < max_score if max_score < 100 else JobMatch.match_score <= max_score,
            )
        )
        count = count_result.scalar() or 0
        results.append(MatchDistribution(range=label, count=count))

    return results


@router.get("/application-funnel", response_model=List[ApplicationFunnel])
async def get_application_funnel(
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """Get application funnel stages."""
    stages = [
        "draft",
        "pending_approval",
        "approved",
        "submitted",
        "under_review",
        "interview_scheduled",
        "interview_completed",
        "offer_received",
        "offer_accepted",
    ]

    total_result = await db.execute(
        select(func.count(Application.id)).where(Application.candidate_id == candidate.id)
    )
    total = total_result.scalar() or 1

    results = []
    for stage in stages:
        count_result = await db.execute(
            select(func.count(Application.id)).where(
                Application.candidate_id == candidate.id,
                Application.status == stage,
            )
        )
        count = count_result.scalar() or 0
        results.append(ApplicationFunnel(
            stage=stage,
            count=count,
            percentage=round((count / total) * 100, 2) if total > 0 else 0,
        ))

    return results


@router.get("/skills-demand", response_model=List[SkillsDemand])
async def get_skills_demand(
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
    limit: int = 20,
):
    """Get top skills in demand from matched jobs."""
    # This would analyze job_analysis.required_skills
    # For now, return placeholder
    return []


@router.get("/source-effectiveness", response_model=List[SourceEffectiveness])
async def get_source_effectiveness(
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """Get job source effectiveness."""
    # This would correlate jobs -> matches -> applications
    # For now, return placeholder
    return []


@router.get("/dashboard", response_model=AnalyticsDashboard)
async def get_dashboard(
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """Get complete dashboard data."""
    overview = await get_overview(candidate, db)
    jobs_discovered = await get_jobs_discovered(candidate, db)
    match_distribution = await get_match_distribution(candidate, db)
    application_funnel = await get_application_funnel(candidate, db)
    skills_demand = await get_skills_demand(candidate, db)
    source_effectiveness = await get_source_effectiveness(candidate, db)

    return AnalyticsDashboard(
        overview=overview,
        jobs_discovered=jobs_discovered,
        match_distribution=match_distribution,
        application_funnel=application_funnel,
        skills_demand=skills_demand,
        source_effectiveness=source_effectiveness,
    )
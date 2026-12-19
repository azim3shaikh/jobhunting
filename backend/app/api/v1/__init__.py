"""API v1 router."""

from fastapi import APIRouter

from app.api.v1 import auth, profile, resume, jobs, matching, shortlist, applications, analytics, notifications, health

router = APIRouter(prefix="/api/v1")

router.include_router(health.router)
router.include_router(auth.router)
router.include_router(profile.router)
router.include_router(resume.router)
router.include_router(jobs.router)
router.include_router(matching.router)
router.include_router(shortlist.router)
router.include_router(applications.router)
router.include_router(analytics.router)
router.include_router(notifications.router)
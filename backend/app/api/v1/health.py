"""Health check API routes."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from app.core.database import get_db
from app.core.config import settings

router = APIRouter(prefix="/health", tags=["Health"])


@router.get("")
async def health_check():
    """Basic health check."""
    return {
        "status": "healthy",
        "version": "1.0.0",
        "environment": settings.APP_ENV,
    }


@router.get("/db")
async def health_check_db(db: AsyncSession = Depends(get_db)):
    """Database health check."""
    try:
        result = await db.execute(text("SELECT 1"))
        result.scalar_one()
        return {"status": "healthy", "database": "connected"}
    except Exception as e:
        return {"status": "unhealthy", "database": "disconnected", "error": str(e)}


@router.get("/ready")
async def readiness_check(db: AsyncSession = Depends(get_db)):
    """Readiness check for Kubernetes."""
    checks = {}

    # Database
    try:
        result = await db.execute(text("SELECT 1"))
        result.scalar_one()
        checks["database"] = "ready"
    except Exception as e:
        checks["database"] = f"not ready: {e}"

    # Ollama (optional)
    try:
        import httpx
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.get(f"{settings.OLLAMA_BASE_URL}/api/tags")
            if resp.status_code == 200:
                checks["ollama"] = "ready"
            else:
                checks["ollama"] = f"not ready: {resp.status_code}"
    except Exception as e:
        checks["ollama"] = f"not ready: {e}"

    all_ready = all(v == "ready" for v in checks.values())

    return {
        "ready": all_ready,
        "checks": checks,
    }
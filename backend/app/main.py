"""Main FastAPI application."""

import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.core.database import init_db, close_db
from app.core.logging import setup_logging, get_logger
from app.api.v1 import router as api_v1_router
from app.api.deps import get_current_user

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    # Startup
    setup_logging()
    logger.info("Starting Job Agent API", env=settings.APP_ENV)

    if not os.getenv("VERCEL"):
        try:
            await init_db()
            logger.info("Database initialized")
        except Exception as e:
            logger.error("Failed to initialize database", error=str(e))
            raise

    yield

    # Shutdown
    logger.info("Shutting down Job Agent API")
    await close_db()
    logger.info("Database connections closed")


app = FastAPI(
    title="Personal AI Job Agent API",
    description="API for AI-powered job discovery, analysis, matching, and application tracking",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs" if settings.APP_ENV != "production" else None,
    redoc_url="/redoc" if settings.APP_ENV != "production" else None,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    logger.error("Unhandled exception", path=request.url.path, error=str(exc), exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"},
    )


# Include API routes
app.include_router(api_v1_router)


# Root endpoint
@app.get("/")
async def root():
    return {
        "name": "Personal AI Job Agent API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/v1/health",
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.APP_HOST,
        port=settings.APP_PORT,
        reload=settings.DEBUG,
    )
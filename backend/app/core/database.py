"""Database configuration and session management."""

import os
from contextlib import asynccontextmanager
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    AsyncEngine,
    create_async_engine,
    async_sessionmaker,
)
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.pool import NullPool

from app.core.config import settings


class Base(DeclarativeBase):
    """Base class for SQLAlchemy models."""
    pass


# Use NullPool in test and serverless (Vercel) environments to avoid stale pooled connections
_use_null_pool = settings.APP_ENV == "test" or bool(os.getenv("VERCEL"))

_connect_args: dict = {"server_settings": {"timezone": "UTC"}}
if settings.database_requires_ssl:
    _connect_args["ssl"] = True

_engine_kwargs: dict = {
    "echo": settings.DEBUG,
    "pool_pre_ping": True,
    "connect_args": _connect_args,
}

if _use_null_pool:
    _engine_kwargs["poolclass"] = NullPool
else:
    _engine_kwargs["pool_size"] = settings.DATABASE_POOL_SIZE
    _engine_kwargs["max_overflow"] = settings.DATABASE_MAX_OVERFLOW

# Create async engine
engine: AsyncEngine = create_async_engine(
    settings.DATABASE_URL,
    **_engine_kwargs,
)

# Create async session factory
async_session_maker = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)


_schema_ready = False


async def ensure_schema() -> None:
    """Create tables on first use, including serverless cold starts."""
    global _schema_ready
    if _schema_ready:
        return
    await init_db()
    _schema_ready = True


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Dependency for FastAPI to get database session."""
    await ensure_schema()
    async with async_session_maker() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


@asynccontextmanager
async def get_db_context() -> AsyncGenerator[AsyncSession, None]:
    """Context manager for database session (for use outside FastAPI)."""
    async with async_session_maker() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def init_db() -> None:
    """Initialize database - create tables if they don't exist."""
    # Import all models to register them
    from app.models import (  # noqa: F401
        candidate,
        resume,
        job,
        job_match,
        shortlist,
        application,
        job_source,
        notification,
        audit_log,
    )

    from sqlalchemy import text

    async with engine.begin() as conn:
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        await conn.run_sync(Base.metadata.create_all)
        await conn.execute(
            text("ALTER TABLE candidates ADD COLUMN IF NOT EXISTS hashed_password VARCHAR(255)")
        )
        await conn.execute(
            text("CREATE UNIQUE INDEX IF NOT EXISTS ix_candidates_email ON candidates (email)")
        )


async def close_db() -> None:
    """Close database connections."""
    await engine.dispose()
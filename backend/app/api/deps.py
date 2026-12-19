"""API dependencies."""

from typing import AsyncGenerator, Optional
from uuid import UUID

from fastapi import Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_db
from app.core.security import get_current_user, get_optional_user, UserContext
from app.models.candidate import Candidate


async def get_current_candidate(
    user: UserContext = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> Candidate:
    """Get current user's candidate profile."""
    result = await db.execute(
        select(Candidate).where(Candidate.user_id == user.user_id)
    )
    candidate = result.scalar_one_or_none()
    if not candidate:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Candidate profile not found. Please create your profile first.",
        )
    return candidate


async def get_optional_candidate(
    user: Optional[UserContext] = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
) -> Optional[Candidate]:
    """Get current user's candidate profile if authenticated."""
    if not user:
        return None
    result = await db.execute(
        select(Candidate).where(Candidate.user_id == user.user_id)
    )
    return result.scalar_one_or_none()


def get_pagination_params(
    page: int = 1,
    page_size: int = 20,
) -> dict:
    """Get pagination parameters."""
    return {
        "page": max(1, page),
        "page_size": min(max(1, page_size), 100),
        "offset": (max(1, page) - 1) * min(max(1, page_size), 100),
    }
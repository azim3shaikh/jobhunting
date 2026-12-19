"""Notifications API routes."""

from typing import List
from uuid import UUID

from app.models.candidate import Candidate
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload

from app.api.deps import get_current_candidate, get_db
from app.models.notification import Notification
from app.schemas.notification import (
    NotificationResponse,
    NotificationListResponse,
    NotificationMarkRead,
    NotificationMarkAllRead,
)

router = APIRouter(prefix="/notifications", tags=["Notifications"])


@router.get("", response_model=NotificationListResponse)
async def list_notifications(
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
    page: int = 1,
    page_size: int = 20,
    unread_only: bool = False,
):
    """List notifications for current user."""
    stmt = select(Notification).where(Notification.user_id == candidate.user_id)

    if unread_only:
        stmt = stmt.where(Notification.is_read == False)

    stmt = stmt.order_by(Notification.created_at.desc())

    # Count total
    count_stmt = select(func.count()).select_from(stmt.subquery())
    total_result = await db.execute(count_stmt)
    total = total_result.scalar() or 0

    # Count unread
    unread_result = await db.execute(
        select(func.count(Notification.id)).where(
            Notification.user_id == candidate.user_id,
            Notification.is_read == False,
        )
    )
    unread_count = unread_result.scalar() or 0

    # Pagination
    offset = (page - 1) * page_size
    stmt = stmt.offset(offset).limit(page_size)

    result = await db.execute(stmt)
    notifications = result.scalars().all()

    return NotificationListResponse(
        notifications=notifications,
        total=total,
        unread_count=unread_count,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size,
    )


@router.get("/unread-count")
async def get_unread_count(
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """Get count of unread notifications."""
    result = await db.execute(
        select(func.count(Notification.id)).where(
            Notification.user_id == candidate.user_id,
            Notification.is_read == False,
        )
    )
    return {"unread_count": result.scalar() or 0}


@router.patch("/{notification_id}/read", response_model=NotificationResponse)
async def mark_notification_read(
    notification_id: str,
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """Mark a notification as read."""
    result = await db.execute(
        select(Notification).where(
            Notification.id == notification_id,
            Notification.user_id == candidate.user_id,
        )
    )
    notification = result.scalar_one_or_none()
    if not notification:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notification not found",
        )

    if not notification.is_read:
        from datetime import datetime
        notification.is_read = True
        notification.read_at = datetime.now()
        await db.commit()
        await db.refresh(notification)

    return notification


@router.post("/mark-read", response_model=dict)
async def mark_notifications_read(
    request: NotificationMarkRead,
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """Mark multiple notifications as read."""
    from datetime import datetime

    result = await db.execute(
        select(Notification).where(
            Notification.id.in_(request.notification_ids),
            Notification.user_id == candidate.user_id,
            Notification.is_read == False,
        )
    )
    notifications = result.scalars().all()

    for notification in notifications:
        notification.is_read = True
        notification.read_at = datetime.now()

    await db.commit()

    return {"marked_read": len(notifications)}


@router.post("/mark-all-read", response_model=dict)
async def mark_all_notifications_read(
    request: NotificationMarkAllRead,
    candidate: Candidate = Depends(get_current_candidate),
    db: AsyncSession = Depends(get_db),
):
    """Mark all notifications as read."""
    from datetime import datetime

    result = await db.execute(
        select(Notification).where(
            Notification.user_id == candidate.user_id,
            Notification.is_read == False,
        )
    )
    notifications = result.scalars().all()

    for notification in notifications:
        notification.is_read = True
        notification.read_at = datetime.now()

    await db.commit()

    return {"marked_read": len(notifications)}
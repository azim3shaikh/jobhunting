"""Notification schemas."""

from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, Field, ConfigDict


class NotificationBase(BaseModel):
    """Base notification fields."""
    type: str = Field(..., pattern="^(job_match|application_update|deadline|system|error)$")
    title: str = Field(..., max_length=255)
    message: str
    data: Optional[dict] = None
    priority: int = Field(default=0, ge=0)


class NotificationCreate(NotificationBase):
    """Create notification."""
    user_id: UUID


class NotificationUpdate(BaseModel):
    """Update notification."""
    is_read: Optional[bool] = None


class NotificationResponse(NotificationBase):
    """Notification response."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID
    is_read: bool
    created_at: datetime
    read_at: Optional[datetime] = None


class NotificationMarkRead(BaseModel):
    """Mark notifications as read request."""
    notification_ids: List[UUID]


class NotificationMarkAllRead(BaseModel):
    """Mark all notifications as read request."""
    pass


class NotificationListResponse(BaseModel):
    """Paginated notification list."""
    notifications: List[NotificationResponse]
    total: int
    unread_count: int
    page: int
    page_size: int
    total_pages: int
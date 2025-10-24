"""
Notifications API
In-app notifications for users (especially Super Admins)
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import and_, desc
from typing import Optional, List
from pydantic import BaseModel
from datetime import datetime, timezone

from app.core.database import get_db
from app.core.permissions import get_current_user
from app.models.user import User
from app.models.notification import Notification

router = APIRouter()


class NotificationResponse(BaseModel):
    """Notification response"""
    id: int
    type: str
    title: str
    message: str
    related_type: Optional[str]
    related_id: Optional[int]
    action_url: Optional[str]
    action_label: Optional[str]
    is_read: bool
    read_at: Optional[str]
    created_at: str
    expires_at: Optional[str]
    
    class Config:
        from_attributes = True


@router.get("/notifications")
async def get_notifications(
    skip: int = 0,
    limit: int = 50,
    unread_only: bool = False,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get user's notifications
    
    Query params:
    - skip: Pagination offset (default 0)
    - limit: Max results (default 50)
    - unread_only: Only unread notifications (default false)
    """
    query = db.query(Notification).filter(Notification.user_id == current_user.id)
    
    # Filter by read status
    if unread_only:
        query = query.filter(Notification.is_read == False)
    
    # Filter expired notifications
    query = query.filter(
        (Notification.expires_at == None) | 
        (Notification.expires_at > datetime.now(timezone.utc))
    )
    
    # Order by created date (newest first)
    query = query.order_by(desc(Notification.created_at))
    
    # Count total before pagination
    total = query.count()
    
    # Apply pagination
    notifications = query.offset(skip).limit(limit).all()
    
    return {
        "notifications": [n.to_dict() for n in notifications],
        "total": total,
        "skip": skip,
        "limit": limit,
        "has_more": (skip + len(notifications)) < total
    }


@router.get("/notifications/unread-count")
async def get_unread_count(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get count of unread notifications (for badge display)
    """
    count = db.query(Notification).filter(
        and_(
            Notification.user_id == current_user.id,
            Notification.is_read == False,
            (Notification.expires_at == None) | 
            (Notification.expires_at > datetime.now(timezone.utc))
        )
    ).count()
    
    return {
        "unread_count": count
    }


@router.post("/notifications/{notification_id}/read")
async def mark_notification_read(
    notification_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Mark a notification as read
    """
    notification = db.query(Notification).filter(
        and_(
            Notification.id == notification_id,
            Notification.user_id == current_user.id
        )
    ).first()
    
    if not notification:
        raise HTTPException(
            status_code=404,
            detail="Notification not found"
        )
    
    if not notification.is_read:
        notification.is_read = True
        notification.read_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(notification)
    
    return {
        "success": True,
        "notification": notification.to_dict()
    }


@router.post("/notifications/mark-all-read")
async def mark_all_read(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Mark all unread notifications as read
    """
    updated = db.query(Notification).filter(
        and_(
            Notification.user_id == current_user.id,
            Notification.is_read == False
        )
    ).update({
        "is_read": True,
        "read_at": datetime.now(timezone.utc)
    })
    
    db.commit()
    
    return {
        "success": True,
        "updated_count": updated
    }


@router.delete("/notifications/{notification_id}")
async def delete_notification(
    notification_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Delete a notification
    """
    notification = db.query(Notification).filter(
        and_(
            Notification.id == notification_id,
            Notification.user_id == current_user.id
        )
    ).first()
    
    if not notification:
        raise HTTPException(
            status_code=404,
            detail="Notification not found"
        )
    
    db.delete(notification)
    db.commit()
    
    return {
        "success": True,
        "message": "Notification deleted"
    }


@router.get("/notifications/{notification_id}")
async def get_notification_detail(
    notification_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get single notification details
    """
    notification = db.query(Notification).filter(
        and_(
            Notification.id == notification_id,
            Notification.user_id == current_user.id
        )
    ).first()
    
    if not notification:
        raise HTTPException(
            status_code=404,
            detail="Notification not found"
        )
    
    # Mark as read automatically when viewed
    if not notification.is_read:
        notification.is_read = True
        notification.read_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(notification)
    
    return notification.to_dict()

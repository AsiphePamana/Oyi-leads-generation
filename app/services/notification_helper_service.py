"""
Notification Helper Service
Helper methods for creating notifications easily
"""

from typing import Optional
from sqlalchemy.orm import Session
from datetime import datetime, timedelta, timezone
from app.models.notification import Notification
from app.models.user import User
import logging

logger = logging.getLogger(__name__)


class NotificationHelperService:
    """Helper service for creating notifications"""
    
    @staticmethod
    def create_notification(
        db: Session,
        user_id: int,
        type: str,
        title: str,
        message: str,
        related_type: Optional[str] = None,
        related_id: Optional[int] = None,
        action_url: Optional[str] = None,
        action_label: Optional[str] = None,
        expires_in_hours: Optional[int] = None
    ) -> Notification:
        """
        Create a notification for a user
        
        Args:
            db: Database session
            user_id: User to notify
            type: Notification type (e.g., 'package_request_new')
            title: Notification title
            message: Notification message
            related_type: Type of related entity (e.g., 'package_request')
            related_id: ID of related entity
            action_url: URL for action button
            action_label: Label for action button
            expires_in_hours: Hours until expiry (optional)
            
        Returns:
            Created Notification object
        """
        expires_at = None
        if expires_in_hours:
            expires_at = datetime.now(timezone.utc) + timedelta(hours=expires_in_hours)
        
        notification = Notification(
            user_id=user_id,
            type=type,
            title=title,
            message=message,
            related_type=related_type,
            related_id=related_id,
            action_url=action_url,
            action_label=action_label,
            expires_at=expires_at
        )
        
        db.add(notification)
        db.commit()
        db.refresh(notification)
        
        logger.info(f"📬 Notification created for user {user_id}: {title}")
        return notification
    
    @staticmethod
    def notify_all_super_admins(
        db: Session,
        type: str,
        title: str,
        message: str,
        related_type: Optional[str] = None,
        related_id: Optional[int] = None,
        action_url: Optional[str] = None,
        action_label: Optional[str] = None
    ) -> int:
        """
        Create notification for all active Super Admins
        
        Returns:
            Number of notifications created
        """
        admins = db.query(User).filter(
            User.role == "super_admin",
            User.is_active == True
        ).all()
        
        count = 0
        for admin in admins:
            NotificationHelperService.create_notification(
                db=db,
                user_id=admin.id,
                type=type,
                title=title,
                message=message,
                related_type=related_type,
                related_id=related_id,
                action_url=action_url,
                action_label=action_label
            )
            count += 1
        
        logger.info(f"📢 {count} Super Admins notified: {title}")
        return count
    
    @staticmethod
    def mark_related_notifications_read(
        db: Session,
        user_id: int,
        related_type: str,
        related_id: int
    ) -> int:
        """
        Mark all notifications related to a specific entity as read
        
        Useful when user takes action on the related item
        
        Returns:
            Number of notifications marked as read
        """
        updated = db.query(Notification).filter(
            Notification.user_id == user_id,
            Notification.related_type == related_type,
            Notification.related_id == related_id,
            Notification.is_read == False
        ).update({
            "is_read": True,
            "read_at": datetime.now(timezone.utc)
        })
        
        db.commit()
        
        if updated > 0:
            logger.info(f"✓ Marked {updated} notifications as read for user {user_id}")
        
        return updated
    
    @staticmethod
    def get_unread_count(db: Session, user_id: int) -> int:
        """Get count of unread notifications for user"""
        return db.query(Notification).filter(
            Notification.user_id == user_id,
            Notification.is_read == False,
            (Notification.expires_at == None) | 
            (Notification.expires_at > datetime.now(timezone.utc))
        ).count()
    
    @staticmethod
    def delete_expired_notifications(db: Session) -> int:
        """
        Delete expired notifications (cleanup job)
        
        Returns:
            Number of notifications deleted
        """
        deleted = db.query(Notification).filter(
            Notification.expires_at != None,
            Notification.expires_at <= datetime.now(timezone.utc)
        ).delete()
        
        db.commit()
        
        if deleted > 0:
            logger.info(f"🗑️  Deleted {deleted} expired notifications")
        
        return deleted

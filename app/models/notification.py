"""
Notification Model
In-app notifications for users (especially Super Admins)
"""

from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class Notification(Base):
    """In-app notification model for users"""
    __tablename__ = "notifications"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    # Notification details
    type = Column(String(50), nullable=False, index=True)  # 'package_request_new', 'package_approved', etc.
    title = Column(String(255), nullable=False)
    message = Column(Text, nullable=False)
    
    # Related entities (for linking to specific records)
    related_type = Column(String(50), nullable=True)  # 'package_request', 'campaign', etc.
    related_id = Column(Integer, nullable=True)  # ID of the related entity
    
    # Action links
    action_url = Column(String(500), nullable=True)  # URL to take action
    action_label = Column(String(100), nullable=True)  # Button text (e.g., "Review Request")
    
    # Status
    is_read = Column(Boolean, default=False, nullable=False, index=True)
    read_at = Column(DateTime(timezone=True), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=True)  # Optional expiry
    
    # Relationships
    user = relationship("User", backref="notifications")
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            "id": self.id,
            "user_id": self.user_id,
            "type": self.type,
            "title": self.title,
            "message": self.message,
            "related_type": self.related_type,
            "related_id": self.related_id,
            "action_url": self.action_url,
            "action_label": self.action_label,
            "is_read": self.is_read,
            "read_at": self.read_at.isoformat() if self.read_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "expires_at": self.expires_at.isoformat() if self.expires_at else None
        }

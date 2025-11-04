"""
User Activity Tracking Model
Tracks user actions, page views, and feature usage for monitoring and analytics
"""

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, JSON, Float, Index
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base
from datetime import datetime, timezone

class UserActivity(Base):
    """Track user activity for monitoring and analytics"""
    __tablename__ = "user_activity"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Activity details
    activity_type = Column(String(50), nullable=False, index=True)  # 'page_view', 'feature_use', 'api_call', 'action'
    activity_name = Column(String(200), nullable=False)  # Specific action name
    activity_category = Column(String(100), nullable=True)  # Category for grouping
    
    # Context
    page_url = Column(String(500), nullable=True)
    page_title = Column(String(200), nullable=True)
    referrer = Column(String(500), nullable=True)
    
    # Technical details
    ip_address = Column(String(45), nullable=True)
    user_agent = Column(String(500), nullable=True)
    device_type = Column(String(50), nullable=True)  # 'desktop', 'mobile', 'tablet'
    browser = Column(String(100), nullable=True)
    os = Column(String(100), nullable=True)
    
    # Session tracking
    session_id = Column(String(100), nullable=True, index=True)
    session_duration = Column(Float, nullable=True)  # Duration in seconds
    
    # Additional data (flexible JSON field)
    extra_data = Column(JSON, nullable=True)  # Renamed from 'metadata' to avoid SQLAlchemy conflict
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    
    # Relationships
    user = relationship("User", foreign_keys=[user_id])
    
    # Indexes for performance
    __table_args__ = (
        Index('idx_user_activity_user_created', 'user_id', 'created_at'),
        Index('idx_user_activity_type_created', 'activity_type', 'created_at'),
        Index('idx_user_activity_session', 'session_id', 'created_at'),
    )
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            "id": self.id,
            "user_id": self.user_id,
            "activity_type": self.activity_type,
            "activity_name": self.activity_name,
            "activity_category": self.activity_category,
            "page_url": self.page_url,
            "page_title": self.page_title,
            "referrer": self.referrer,
            "ip_address": self.ip_address,
            "user_agent": self.user_agent,
            "device_type": self.device_type,
            "browser": self.browser,
            "os": self.os,
            "session_id": self.session_id,
            "session_duration": self.session_duration,
            "extra_data": self.extra_data,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }


class UserSession(Base):
    """Track user sessions for real-time monitoring"""
    __tablename__ = "user_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    session_id = Column(String(100), unique=True, nullable=False, index=True)
    
    # Session details
    started_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    last_activity_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    ended_at = Column(DateTime(timezone=True), nullable=True)
    
    # Session metrics
    page_views = Column(Integer, default=0)
    actions_count = Column(Integer, default=0)
    duration_seconds = Column(Float, default=0.0)
    
    # Technical details
    ip_address = Column(String(45), nullable=True)
    user_agent = Column(String(500), nullable=True)
    device_type = Column(String(50), nullable=True)
    browser = Column(String(100), nullable=True)
    os = Column(String(100), nullable=True)
    
    # Status
    is_active = Column(String(20), default='active')  # 'active', 'idle', 'ended'
    
    # Relationships
    user = relationship("User", foreign_keys=[user_id])
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            "id": self.id,
            "user_id": self.user_id,
            "session_id": self.session_id,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "last_activity_at": self.last_activity_at.isoformat() if self.last_activity_at else None,
            "ended_at": self.ended_at.isoformat() if self.ended_at else None,
            "page_views": self.page_views,
            "actions_count": self.actions_count,
            "duration_seconds": self.duration_seconds,
            "ip_address": self.ip_address,
            "user_agent": self.user_agent,
            "device_type": self.device_type,
            "browser": self.browser,
            "os": self.os,
            "is_active": self.is_active
        }

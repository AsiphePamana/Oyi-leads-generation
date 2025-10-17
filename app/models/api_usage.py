"""
API Usage Tracking Models
Track usage of external APIs (Apify, Hunter.io, etc.)
"""

from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, Text, Enum as SQLEnum
from sqlalchemy.sql import func
from datetime import datetime, timezone
import enum
from app.core.database import Base


class APIProvider(str, enum.Enum):
    """API providers"""
    APIFY_GOOGLE_MAPS = "apify_google_maps"
    APIFY_LINKEDIN = "apify_linkedin"
    APIFY_FACEBOOK = "apify_facebook"
    HUNTER_IO = "hunter_io"
    OPENAI = "openai"


class UsageStatus(str, enum.Enum):
    """Usage status"""
    NORMAL = "normal"
    WARNING = "warning"  # 70-89%
    CRITICAL = "critical"  # 90%+
    EXCEEDED = "exceeded"  # 100%+


class APIUsageLog(Base):
    """Log individual API calls"""
    __tablename__ = "api_usage_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    provider = Column(SQLEnum(APIProvider), nullable=False, index=True)
    
    # Request details
    endpoint = Column(String, nullable=True)
    method = Column(String, nullable=True)
    
    # Usage metrics
    credits_used = Column(Float, default=0.0)
    requests_count = Column(Integer, default=1)
    
    # Response details
    success = Column(Boolean, default=True)
    error_message = Column(Text, nullable=True)
    response_time_ms = Column(Integer, nullable=True)
    
    # Metadata
    organization_id = Column(Integer, nullable=True)
    user_id = Column(Integer, nullable=True)
    
    # Timestamp
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)


class APIQuota(Base):
    """API quota and limits"""
    __tablename__ = "api_quotas"
    
    id = Column(Integer, primary_key=True, index=True)
    provider = Column(SQLEnum(APIProvider), nullable=False, unique=True, index=True)
    
    # API credentials (encrypted in production)
    api_key = Column(String, nullable=False)
    
    # Quota limits
    monthly_limit = Column(Float, nullable=True)  # Credits or requests
    daily_limit = Column(Float, nullable=True)
    
    # Current usage
    current_month_usage = Column(Float, default=0.0)
    current_day_usage = Column(Float, default=0.0)
    
    # Reset dates
    last_reset_date = Column(DateTime(timezone=True), nullable=True)
    next_reset_date = Column(DateTime(timezone=True), nullable=True)
    
    # Status
    status = Column(SQLEnum(UsageStatus), default=UsageStatus.NORMAL)
    is_active = Column(Boolean, default=True)
    
    # Notification settings
    notify_at_percentage = Column(Integer, default=90)  # Notify at 90%
    last_notification_sent = Column(DateTime(timezone=True), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    def get_usage_percentage(self) -> float:
        """Calculate usage percentage"""
        if not self.monthly_limit or self.monthly_limit == 0:
            return 0.0
        return (self.current_month_usage / self.monthly_limit) * 100
    
    def should_notify(self) -> bool:
        """Check if notification should be sent"""
        usage_pct = self.get_usage_percentage()
        
        # Don't notify if below threshold
        if usage_pct < self.notify_at_percentage:
            return False
        
        # Don't notify if already sent in last 24 hours
        if self.last_notification_sent:
            hours_since_last = (datetime.now(timezone.utc) - self.last_notification_sent).total_seconds() / 3600
            if hours_since_last < 24:
                return False
        
        return True
    
    def to_dict(self):
        """Convert to dictionary"""
        usage_pct = self.get_usage_percentage()
        
        return {
            "id": self.id,
            "provider": self.provider.value,
            "monthly_limit": self.monthly_limit,
            "current_usage": self.current_month_usage,
            "usage_percentage": round(usage_pct, 2),
            "status": self.status.value,
            "is_active": self.is_active,
            "notify_at_percentage": self.notify_at_percentage,
            "last_notification_sent": self.last_notification_sent.isoformat() if self.last_notification_sent else None,
            "next_reset_date": self.next_reset_date.isoformat() if self.next_reset_date else None
        }


class APINotification(Base):
    """API usage notifications"""
    __tablename__ = "api_notifications"
    
    id = Column(Integer, primary_key=True, index=True)
    provider = Column(SQLEnum(APIProvider), nullable=False, index=True)
    
    # Notification details
    notification_type = Column(String, nullable=False)  # "warning", "critical", "exceeded"
    message = Column(Text, nullable=False)
    usage_percentage = Column(Float, nullable=False)
    
    # Status
    is_read = Column(Boolean, default=False)
    read_at = Column(DateTime(timezone=True), nullable=True)
    read_by_user_id = Column(Integer, nullable=True)
    
    # Timestamp
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            "id": self.id,
            "provider": self.provider.value,
            "notification_type": self.notification_type,
            "message": self.message,
            "usage_percentage": self.usage_percentage,
            "is_read": self.is_read,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }

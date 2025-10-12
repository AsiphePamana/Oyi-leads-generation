from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from enum import Enum

from app.core.database import Base


class EventType(str, Enum):
    """Email event types for detailed tracking"""
    QUEUED = "queued"
    SENT = "sent"
    DELIVERED = "delivered"
    OPENED = "opened"
    CLICKED = "clicked"
    BOUNCED = "bounced"
    SOFT_BOUNCE = "soft_bounce"
    HARD_BOUNCE = "hard_bounce"
    UNSUBSCRIBED = "unsubscribed"
    SPAM_COMPLAINT = "spam_complaint"
    FAILED = "failed"


class EmailEvent(Base):
    """Detailed email event tracking for analytics"""
    __tablename__ = "email_events"

    id = Column(Integer, primary_key=True, index=True)
    
    # Email send relationship
    email_send_id = Column(Integer, ForeignKey("email_sends.id"), nullable=False)
    
    # Event details
    event_type = Column(SQLEnum(EventType), nullable=False, index=True)
    event_data = Column(Text)  # JSON data with event-specific information
    
    # Tracking information
    user_agent = Column(String(500))
    ip_address = Column(String(45))  # IPv6 compatible
    clicked_url = Column(String(1000))  # For click events
    
    # Provider information
    provider_event_id = Column(String(255))
    provider_timestamp = Column(DateTime(timezone=True))
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    email_send = relationship("EmailSend", back_populates="email_events")
    
    def __repr__(self):
        return f"<EmailEvent(id={self.id}, type='{self.event_type}', email_send_id={self.email_send_id})>"

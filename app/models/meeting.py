from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean, Enum as SQLEnum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from enum import Enum

from app.core.database import Base


class MeetingStatus(str, Enum):
    """Meeting status"""
    SCHEDULED = "scheduled"
    CONFIRMED = "confirmed"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    NO_SHOW = "no_show"
    RESCHEDULED = "rescheduled"


class MeetingType(str, Enum):
    """Meeting type"""
    DISCOVERY = "discovery"
    DEMO = "demo"
    CONSULTATION = "consultation"
    FOLLOW_UP = "follow_up"
    CLOSING = "closing"
    CUSTOM = "custom"


class Meeting(Base):
    """Meeting schedule tracking"""
    __tablename__ = "meetings"

    id = Column(Integer, primary_key=True, index=True)
    
    # Relationships
    lead_id = Column(Integer, ForeignKey("leads.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False, index=True)
    campaign_id = Column(Integer, ForeignKey("campaigns.id"), nullable=True)
    
    # Meeting details
    title = Column(String(500), nullable=False)
    description = Column(Text, nullable=True)
    meeting_type = Column(SQLEnum(MeetingType), nullable=False, default=MeetingType.DISCOVERY)
    status = Column(SQLEnum(MeetingStatus), nullable=False, default=MeetingStatus.SCHEDULED, index=True)
    
    # Scheduling
    scheduled_at = Column(DateTime(timezone=True), nullable=False, index=True)
    duration_minutes = Column(Integer, default=30)  # Meeting duration
    timezone = Column(String(100), default="UTC")
    
    # Meeting link/location
    meeting_link = Column(String(1000), nullable=True)  # Zoom, Google Meet, etc.
    meeting_location = Column(String(500), nullable=True)  # Physical location
    
    # Calendar integration
    calendar_event_id = Column(String(255), nullable=True)  # External calendar ID
    calendly_event_uri = Column(String(500), nullable=True)  # Calendly event URI
    
    # AI-related
    created_by_ai = Column(Boolean, default=False)  # Was this scheduled by AI?
    ai_confidence_score = Column(Integer, nullable=True)  # AI confidence (0-100)
    
    # Notifications
    user_notified_at = Column(DateTime(timezone=True), nullable=True)
    lead_notified_at = Column(DateTime(timezone=True), nullable=True)
    reminder_sent_at = Column(DateTime(timezone=True), nullable=True)
    
    # Outcome
    completed_at = Column(DateTime(timezone=True), nullable=True)
    outcome_notes = Column(Text, nullable=True)
    next_steps = Column(Text, nullable=True)
    
    # Cancellation
    cancelled_at = Column(DateTime(timezone=True), nullable=True)
    cancellation_reason = Column(Text, nullable=True)
    cancelled_by = Column(String(50), nullable=True)  # 'user', 'lead', 'system'
    
    # Metadata
    notes = Column(Text, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relationships
    lead = relationship("Lead", back_populates="meetings")
    user = relationship("User")
    organization = relationship("Organization")
    campaign = relationship("Campaign", back_populates="meetings")
    
    def __repr__(self):
        return f"<Meeting(id={self.id}, lead_id={self.lead_id}, status='{self.status}', scheduled_at='{self.scheduled_at}')>"

from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean, Enum as SQLEnum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from enum import Enum

from app.core.database import Base


class FollowUpStatus(str, Enum):
    """Follow-up status"""
    PENDING = "pending"
    SCHEDULED = "scheduled"
    SENT = "sent"
    FAILED = "failed"
    CANCELLED = "cancelled"


class FollowUpType(str, Enum):
    """Follow-up type"""
    FIRST = "first"  # First follow-up (Day 4)
    SECOND = "second"  # Second follow-up (Day 11)
    CUSTOM = "custom"  # Custom follow-up


class FollowUp(Base):
    """Follow-up email tracking"""
    __tablename__ = "followups"

    id = Column(Integer, primary_key=True, index=True)
    
    # Relationships
    lead_id = Column(Integer, ForeignKey("leads.id"), nullable=False, index=True)
    campaign_id = Column(Integer, ForeignKey("campaigns.id"), nullable=True, index=True)
    email_send_id = Column(Integer, ForeignKey("email_sends.id"), nullable=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False, index=True)
    
    # Follow-up details
    followup_type = Column(SQLEnum(FollowUpType), nullable=False, default=FollowUpType.FIRST)
    followup_number = Column(Integer, nullable=False, default=1)  # 1 or 2
    status = Column(SQLEnum(FollowUpStatus), nullable=False, default=FollowUpStatus.PENDING, index=True)
    
    # Email content
    subject = Column(String(500))
    body = Column(Text)
    template_id = Column(Integer, ForeignKey("email_templates.id"), nullable=True)
    
    # Scheduling
    scheduled_at = Column(DateTime(timezone=True), nullable=False, index=True)
    sent_at = Column(DateTime(timezone=True), nullable=True)
    
    # Response tracking
    responded_at = Column(DateTime(timezone=True), nullable=True)
    response_content = Column(Text, nullable=True)
    
    # Metadata
    notes = Column(Text, nullable=True)
    error_message = Column(Text, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relationships
    lead = relationship("Lead", back_populates="followups")
    campaign = relationship("Campaign", back_populates="followups")
    user = relationship("User")
    organization = relationship("Organization")
    email_send = relationship("EmailSend")
    template = relationship("EmailTemplate")
    
    def __repr__(self):
        return f"<FollowUp(id={self.id}, lead_id={self.lead_id}, type='{self.followup_type}', status='{self.status}')>"

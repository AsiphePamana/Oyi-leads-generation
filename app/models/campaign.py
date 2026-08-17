from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey, Enum as SQLEnum, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from enum import Enum

from app.core.database import Base


class CampaignStatus(str, Enum):
    """Campaign status options"""
    DRAFT = "draft"
    SCHEDULED = "scheduled"
    SENDING = "sending"
    RUNNING = "running"
    SENT = "sent"
    PAUSED = "paused"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    FAILED = "failed"


class CampaignType(str, Enum):
    """Campaign type options"""
    ONE_TIME = "one_time"
    SEQUENCE = "sequence"
    DRIP = "drip"
    FOLLOW_UP = "follow_up"


class Campaign(Base):
    """Email campaign model"""
    __tablename__ = "campaigns"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text)
    
    # Campaign configuration
    campaign_type = Column(SQLEnum(CampaignType, values_callable=lambda x: [e.value for e in x]), nullable=False, default=CampaignType.ONE_TIME)
    status = Column(SQLEnum(CampaignStatus, values_callable=lambda x: [e.value for e in x]), nullable=False, default=CampaignStatus.DRAFT)
    
    # Email template and content
    email_template_id = Column(Integer, ForeignKey("email_templates.id"), nullable=True)
    
    # Direct email content (used when no template is selected)
    subject = Column(String(500), nullable=True)
    body = Column(Text, nullable=True)
    
    # Scheduling
    scheduled_at = Column(DateTime(timezone=True))
    started_at = Column(DateTime(timezone=True))
    completed_at = Column(DateTime(timezone=True))
    
    # Targeting and filters
    target_lead_ids = Column(Text)  # JSON array of lead IDs
    lead_filters = Column(Text)     # JSON object with filter criteria
    
    # Sending configuration
    send_immediately = Column(Boolean, default=False)
    batch_size = Column(Integer, default=50)  # Emails per batch
    batch_delay_minutes = Column(Integer, default=5)  # Delay between batches
    
    # Ownership and organization
    created_by_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)
    
    # Statistics (will be calculated from email_sends)
    total_recipients = Column(Integer, default=0)
    emails_sent = Column(Integer, default=0)
    emails_failed = Column(Integer, default=0)  # Permanently failed (after max retries)
    emails_delivered = Column(Integer, default=0)
    emails_opened = Column(Integer, default=0)
    emails_clicked = Column(Integer, default=0)
    emails_bounced = Column(Integer, default=0)
    emails_unsubscribed = Column(Integer, default=0)
    
    # Calculated rates
    delivery_rate = Column(Float, default=0.0)
    open_rate = Column(Float, default=0.0)
    click_rate = Column(Float, default=0.0)
    bounce_rate = Column(Float, default=0.0)
    unsubscribe_rate = Column(Float, default=0.0)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    created_by = relationship("User", back_populates="campaigns")
    organization = relationship("Organization", back_populates="campaigns")
    email_template = relationship("EmailTemplate", back_populates="campaigns")
    email_sends = relationship("EmailSend", back_populates="campaign", cascade="all, delete-orphan")
    email_responses = relationship("EmailResponse", back_populates="campaign", cascade="all, delete-orphan")
    followups = relationship("FollowUp", back_populates="campaign", cascade="all, delete-orphan")
    meetings = relationship("Meeting", back_populates="campaign", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Campaign(id={self.id}, name='{self.name}', status='{self.status}')>"
    
    def calculate_rates(self):
        """Calculate email performance rates"""
        if self.emails_sent > 0:
            self.delivery_rate = (self.emails_delivered / self.emails_sent) * 100
            self.bounce_rate = (self.emails_bounced / self.emails_sent) * 100
            self.unsubscribe_rate = (self.emails_unsubscribed / self.emails_sent) * 100
            
        if self.emails_delivered > 0:
            self.open_rate = (self.emails_opened / self.emails_delivered) * 100
            
        if self.emails_opened > 0:
            self.click_rate = (self.emails_clicked / self.emails_opened) * 100

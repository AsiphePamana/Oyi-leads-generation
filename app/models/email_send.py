from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey, Enum as SQLEnum, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from enum import Enum
import uuid

from app.core.database import Base


class EmailStatus(str, Enum):
    """Email send status options"""
    PENDING = "pending"
    QUEUED = "queued"
    SENDING = "sending"
    SENT = "sent"
    DELIVERED = "delivered"
    OPENED = "opened"
    CLICKED = "clicked"
    BOUNCED = "bounced"
    FAILED = "failed"
    UNSUBSCRIBED = "unsubscribed"


class EmailSend(Base):
    """Individual email send tracking model"""
    __tablename__ = "email_sends"

    id = Column(Integer, primary_key=True, index=True)
    
    # Unique tracking identifier
    tracking_id = Column(String(36), unique=True, index=True, default=lambda: str(uuid.uuid4()))
    
    # Campaign and lead relationship
    campaign_id = Column(Integer, ForeignKey("campaigns.id"), nullable=False)
    lead_id = Column(Integer, ForeignKey("leads.id"), nullable=False)
    
    # Email details
    recipient_email = Column(String(255), nullable=False, index=True)
    recipient_name = Column(String(255))
    subject = Column(String(500), nullable=False)
    html_content = Column(Text)
    text_content = Column(Text)
    
    # Attachments (JSON array of attachment metadata from template)
    attachments = Column(JSON)  # JSON: [{"filename": "doc.pdf", "path": "/uploads/...", "size": 12345, "content_type": "application/pdf"}]
    
    # Sending status and tracking
    status = Column(SQLEnum(EmailStatus), nullable=False, default=EmailStatus.PENDING)
    
    # Timestamps for email lifecycle
    queued_at = Column(DateTime(timezone=True))
    sent_at = Column(DateTime(timezone=True))
    delivered_at = Column(DateTime(timezone=True))
    opened_at = Column(DateTime(timezone=True))
    first_clicked_at = Column(DateTime(timezone=True))
    bounced_at = Column(DateTime(timezone=True))
    unsubscribed_at = Column(DateTime(timezone=True))
    
    # Tracking metrics
    open_count = Column(Integer, default=0)
    click_count = Column(Integer, default=0)
    
    # Error handling
    error_message = Column(Text)
    retry_count = Column(Integer, default=0)
    max_retries = Column(Integer, default=3)
    
    # Email provider response
    provider_message_id = Column(String(255))  # Message ID from email provider
    provider_response = Column(Text)  # Full response from email provider
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    campaign = relationship("Campaign", back_populates="email_sends")
    lead = relationship("Lead", back_populates="email_sends")
    email_events = relationship("EmailEvent", back_populates="email_send", cascade="all, delete-orphan")
    responses = relationship("EmailResponse", back_populates="email_send", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<EmailSend(id={self.id}, tracking_id='{self.tracking_id}', status='{self.status}')>"
    
    def mark_opened(self):
        """Mark email as opened and update timestamps"""
        if self.status in [EmailStatus.SENT, EmailStatus.DELIVERED]:
            self.status = EmailStatus.OPENED
            if not self.opened_at:
                self.opened_at = func.now()
            self.open_count += 1
    
    def mark_clicked(self):
        """Mark email as clicked and update timestamps"""
        if self.status in [EmailStatus.SENT, EmailStatus.DELIVERED, EmailStatus.OPENED]:
            self.status = EmailStatus.CLICKED
            if not self.first_clicked_at:
                self.first_clicked_at = func.now()
            if not self.opened_at:  # Auto-mark as opened if clicked
                self.opened_at = func.now()
                self.open_count += 1
            self.click_count += 1

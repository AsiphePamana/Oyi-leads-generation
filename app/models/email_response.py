"""
Email Response Model
Tracks email replies from recipients
"""

from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime, timezone
import enum

from app.core.database import Base


class ResponseSentiment(str, enum.Enum):
    """Email response sentiment"""
    POSITIVE = "positive"
    NEUTRAL = "neutral"
    NEGATIVE = "negative"
    UNKNOWN = "unknown"


class ResponseIntent(str, enum.Enum):
    """Email response intent"""
    INTERESTED = "interested"
    NOT_INTERESTED = "not_interested"
    MEETING_REQUEST = "meeting_request"
    QUESTION = "question"
    OUT_OF_OFFICE = "out_of_office"
    UNSUBSCRIBE = "unsubscribe"
    UNKNOWN = "unknown"


class EmailResponse(Base):
    """Email response from recipient"""
    __tablename__ = "email_responses"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Foreign Keys
    email_send_id = Column(Integer, ForeignKey("email_sends.id"), nullable=False, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id"), nullable=True, index=True)
    campaign_id = Column(Integer, ForeignKey("campaigns.id"), nullable=True, index=True)
    
    # Email Details
    message_id = Column(String(255), unique=True, index=True)  # Email Message-ID header
    from_email = Column(String(255), nullable=False, index=True)
    subject = Column(String(500))
    body = Column(Text)
    
    # AI Analysis
    sentiment = Column(SQLEnum(ResponseSentiment), default=ResponseSentiment.UNKNOWN)
    intent = Column(SQLEnum(ResponseIntent), default=ResponseIntent.UNKNOWN)
    confidence_score = Column(Integer, default=0)  # 0-100
    key_points = Column(Text)  # JSON string of key points
    suggested_action = Column(Text)
    
    # Auto-Reply
    auto_replied = Column(Boolean, default=False)
    auto_reply_sent_at = Column(DateTime(timezone=True))
    
    # Timestamps
    received_at = Column(DateTime(timezone=True), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relationships
    email_send = relationship("EmailSend", back_populates="responses")
    lead = relationship("Lead", back_populates="email_responses")
    campaign = relationship("Campaign", back_populates="email_responses")

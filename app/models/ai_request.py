from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, Float, ForeignKey, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime, timezone
import enum

from app.core.database import Base


class AIRequestType(str, enum.Enum):
    EMAIL_GENERATION = "email_generation"
    RESPONSE_ANALYSIS = "response_analysis"
    LEAD_SCORING = "lead_scoring"
    CAMPAIGN_OPTIMIZATION = "campaign_optimization"
    LEAD_SCRAPING = "lead_scraping"


class AIRequestStatus(str, enum.Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class AIRequest(Base):
    """Model for tracking AI requests and usage"""
    
    __tablename__ = "ai_requests"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False, index=True)
    
    # Request details
    request_type = Column(Enum(AIRequestType), nullable=False, index=True)
    status = Column(Enum(AIRequestStatus), default=AIRequestStatus.PENDING, index=True)
    
    # Input/Output
    input_data = Column(Text)  # JSON string of input parameters
    output_data = Column(Text)  # JSON string of AI response
    error_message = Column(Text)
    
    # Metrics
    tokens_used = Column(Integer, default=0)
    processing_time_ms = Column(Integer)  # Processing time in milliseconds
    cost_cents = Column(Integer, default=0)  # Cost in cents
    
    # Metadata
    model_used = Column(String(100))
    api_version = Column(String(50))
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    started_at = Column(DateTime(timezone=True))
    completed_at = Column(DateTime(timezone=True))
    
    # Relationships
    user = relationship("User", back_populates="ai_requests")
    organization = relationship("Organization", back_populates="ai_requests")
    
    def __repr__(self):
        return f"<AIRequest(id={self.id}, type={self.request_type}, status={self.status})>"
    
    def mark_started(self):
        """Mark request as started"""
        self.status = AIRequestStatus.PROCESSING
        self.started_at = datetime.now(timezone.utc)
    
    def mark_completed(self, output_data: str, tokens_used: int = 0, cost_cents: int = 0):
        """Mark request as completed"""
        self.status = AIRequestStatus.COMPLETED
        self.completed_at = datetime.now(timezone.utc)
        self.output_data = output_data
        self.tokens_used = tokens_used
        self.cost_cents = cost_cents
        
        if self.started_at:
            self.processing_time_ms = int((self.completed_at - self.started_at).total_seconds() * 1000)
    
    def mark_failed(self, error_message: str):
        """Mark request as failed"""
        self.status = AIRequestStatus.FAILED
        self.completed_at = datetime.now(timezone.utc)
        self.error_message = error_message
        
        if self.started_at:
            self.processing_time_ms = int((self.completed_at - self.started_at).total_seconds() * 1000)


class AIGeneratedContent(Base):
    """Model for storing AI-generated content"""
    
    __tablename__ = "ai_generated_content"
    
    id = Column(Integer, primary_key=True, index=True)
    ai_request_id = Column(Integer, ForeignKey("ai_requests.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False, index=True)
    
    # Content details
    content_type = Column(String(50), nullable=False, index=True)  # email_subject, email_body, etc.
    content = Column(Text, nullable=False)
    
    # Metadata
    language = Column(String(10), default="en")
    tone = Column(String(50))  # professional, casual, friendly, etc.
    target_audience = Column(String(100))
    
    # Quality metrics
    quality_score = Column(Float)  # 0-100 quality score
    personalization_score = Column(Float)  # 0-100 personalization score
    
    # Usage tracking
    is_used = Column(Boolean, default=False)
    used_at = Column(DateTime(timezone=True))
    
    # Feedback
    user_rating = Column(Integer)  # 1-5 star rating
    user_feedback = Column(Text)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    ai_request = relationship("AIRequest", backref="generated_content")
    user = relationship("User", back_populates="ai_generated_content")
    organization = relationship("Organization", back_populates="ai_generated_content")
    
    def __repr__(self):
        return f"<AIGeneratedContent(id={self.id}, type={self.content_type}, score={self.quality_score})>"
    
    def mark_used(self):
        """Mark content as used"""
        self.is_used = True
        self.used_at = datetime.now(timezone.utc)
    
    def add_feedback(self, rating: int, feedback: str = None):
        """Add user feedback"""
        self.user_rating = rating
        self.user_feedback = feedback


class LeadScore(Base):
    """Model for storing AI-calculated lead scores"""
    
    __tablename__ = "lead_scores"
    
    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id"), nullable=False, index=True)
    ai_request_id = Column(Integer, ForeignKey("ai_requests.id"), nullable=True, index=True)
    
    # Score details
    score = Column(Float, nullable=False, index=True)  # 0-100 lead score
    confidence = Column(Float)  # 0-100 confidence in score
    
    # Scoring factors
    factors = Column(Text)  # JSON string of scoring factors
    recommendations = Column(Text)  # JSON string of recommendations
    
    # Metadata
    model_version = Column(String(50))
    calculation_method = Column(String(50))  # ai, manual, hybrid
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    expires_at = Column(DateTime(timezone=True))  # When score becomes stale
    
    # Relationships
    lead = relationship("Lead", back_populates="scores")
    ai_request = relationship("AIRequest", backref="lead_scores")
    
    def __repr__(self):
        return f"<LeadScore(id={self.id}, lead_id={self.lead_id}, score={self.score})>"
    
    def is_expired(self) -> bool:
        """Check if score is expired"""
        if not self.expires_at:
            return False
        return datetime.now(timezone.utc) > self.expires_at

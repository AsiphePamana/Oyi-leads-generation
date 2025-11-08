from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base

class Organization(Base):
    __tablename__ = "organizations"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=True)
    website = Column(String(255), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    created_by_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    
    # Subscription Package
    package_id = Column(Integer, ForeignKey("packages.id"), nullable=True)
    
    # Trial tracking
    trial_start_date = Column(DateTime(timezone=True), nullable=True)
    trial_end_date = Column(DateTime(timezone=True), nullable=True)
    is_trial_expired = Column(Boolean, default=False)
    
    # Legacy quotas (will be overridden by package)
    lead_generation_limit = Column(Integer, default=1000)
    lead_generation_used = Column(Integer, default=0, nullable=False)
    email_sending_limit = Column(Integer, default=1000)
    
    # Quota usage tracking
    email_quota_used = Column(Integer, default=0, nullable=False)
    lead_quota_used = Column(Integer, default=0, nullable=False)
    ai_quota_used = Column(Integer, default=0, nullable=False)
    scraping_quota_used = Column(Integer, default=0, nullable=False)
    
    # Relationships
    package = relationship("Package", foreign_keys=[package_id])
    user_organizations = relationship("UserOrganization", back_populates="organization")
    teams = relationship("Team", back_populates="organization")
    created_by = relationship("User", back_populates="created_organizations")
    invitations = relationship("Invitation", back_populates="organization")
    
    # Lead Management Relationships
    leads = relationship("Lead", back_populates="organization")
    lead_sources = relationship("LeadSource", back_populates="organization")
    
    # Email Campaign Relationships
    email_templates = relationship("EmailTemplate", back_populates="organization")
    campaigns = relationship("Campaign", back_populates="organization")
    
    # AI Relationships
    ai_requests = relationship("AIRequest", back_populates="organization")
    ai_generated_content = relationship("AIGeneratedContent", back_populates="organization")
    
    # Scraping Relationships
    scraping_jobs = relationship("ScrapingJob", back_populates="organization")
    scraping_quotas = relationship("ScrapingQuota", back_populates="organization")
    
    def __repr__(self):
        return f"<Organization(id={self.id}, name='{self.name}')>"

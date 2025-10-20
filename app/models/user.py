from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum, Text
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base
import enum

class UserRole(str, enum.Enum):
    SUPER_ADMIN = "super_admin"
    ADMIN = "admin"
    MEMBER = "member"

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(Enum(UserRole), default=UserRole.MEMBER, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    is_email_verified = Column(Boolean, default=False, nullable=False)
    first_name = Column(String(100), nullable=True)
    last_name = Column(String(100), nullable=True)
    company_name = Column(String(200), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # SMTP Configuration
    smtp_host = Column(String(255), nullable=True)
    smtp_port = Column(Integer, nullable=True)
    smtp_username = Column(String(255), nullable=True)
    smtp_password = Column(String(255), nullable=True)
    smtp_use_tls = Column(Boolean, default=True, nullable=True)
    smtp_use_ssl = Column(Boolean, default=False, nullable=True)
    
    # Email Settings
    email_from_name = Column(String(255), nullable=True)
    email_from_address = Column(String(255), nullable=True)
    email_signature = Column(Text, nullable=True)
    
    # IMAP Configuration (for receiving email replies)
    imap_host = Column(String(255), nullable=True)
    imap_port = Column(Integer, nullable=True)
    imap_username = Column(String(255), nullable=True)
    imap_password = Column(String(255), nullable=True)
    imap_use_ssl = Column(Boolean, default=True, nullable=True)
    
    # Profile Settings
    phone = Column(String(50), nullable=True)
    timezone = Column(String(50), default="UTC", nullable=True)
    
    # Notification Preferences
    email_notifications = Column(Boolean, default=True, nullable=True)
    lead_notifications = Column(Boolean, default=True, nullable=True)
    campaign_notifications = Column(Boolean, default=True, nullable=True)
    response_notifications = Column(Boolean, default=True, nullable=True)
    meeting_notifications = Column(Boolean, default=True, nullable=True)
    
    # Relationships
    user_organizations = relationship("UserOrganization", back_populates="user", cascade="all, delete-orphan")
    user_teams = relationship("UserTeam", back_populates="user", cascade="all, delete-orphan")
    created_organizations = relationship("Organization", back_populates="created_by")
    created_teams = relationship("Team", back_populates="created_by")
    sent_invitations = relationship("Invitation", back_populates="invited_by")
    verification_tokens = relationship("VerificationToken", back_populates="user")
    
    # Lead Management Relationships
    assigned_leads = relationship("Lead", foreign_keys="Lead.assigned_to_user_id", back_populates="assigned_to")
    created_leads = relationship("Lead", foreign_keys="Lead.created_by_user_id", back_populates="created_by")
    created_lead_sources = relationship("LeadSource", back_populates="created_by")
    lead_notes = relationship("LeadNote", back_populates="created_by")
    lead_activities = relationship("LeadActivity", back_populates="created_by")
    
    # Email Campaign Relationships
    email_templates = relationship("EmailTemplate", back_populates="created_by")
    campaigns = relationship("Campaign", back_populates="created_by")
    
    # AI Relationships
    ai_requests = relationship("AIRequest", back_populates="user")
    ai_generated_content = relationship("AIGeneratedContent", back_populates="user")
    
    # Scraping Relationships
    scraping_jobs = relationship("ScrapingJob", back_populates="user")
    scraping_quotas = relationship("ScrapingQuota", back_populates="user")
    
    def __repr__(self):
        return f"<User(id={self.id}, email='{self.email}', role='{self.role}')>"

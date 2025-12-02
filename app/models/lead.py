from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, Enum, Numeric
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base
import enum
from datetime import datetime, timezone

class LeadStatus(str, enum.Enum):
    NEW = "new"
    CONTACTED = "contacted"
    QUALIFIED = "qualified"
    PROPOSAL = "proposal"
    NEGOTIATION = "negotiation"
    CLOSED_WON = "closed_won"
    CLOSED_LOST = "closed_lost"
    NURTURING = "nurturing"
    UNQUALIFIED = "unqualified"

class EmailOutreachStatus(str, enum.Enum):
    NEW = "new"        # Lead exists but no email has been sent yet
    PENDING = "pending"  # Lead was created but email send action hasn't been triggered yet
    SENT = "sent"      # Email has been successfully delivered

class LeadPriority(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"

class Lead(Base):
    __tablename__ = "leads"

    id = Column(Integer, primary_key=True, index=True)
    
    # Contact Information
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    email = Column(String(255), nullable=True, index=True)  # Email is optional - phone is often enough!
    email_source = Column(String(50), nullable=True)  # Source of the email (website, domain_pattern, directory_mining, social_media, whois_dns, multi_engine_search)
    phone = Column(String(20), nullable=True)
    company = Column(String(200), nullable=True)
    job_title = Column(String(150), nullable=True)
    
    # Lead Details
    status = Column(Enum(LeadStatus), default=LeadStatus.NEW, nullable=False, index=True)
    email_outreach_status = Column(Enum(EmailOutreachStatus), default=EmailOutreachStatus.NEW, nullable=False, index=True)
    priority = Column(Enum(LeadPriority), default=LeadPriority.MEDIUM, nullable=False)
    estimated_value = Column(Numeric(10, 2), nullable=True)  # Potential deal value
    
    # Source and Attribution
    source_id = Column(Integer, ForeignKey("lead_sources.id"), nullable=True)
    source_details = Column(Text, nullable=True)  # Additional source information
    
    # Organization and Team Assignment
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False, index=True)
    team_id = Column(Integer, ForeignKey("teams.id"), nullable=True, index=True)
    assigned_to_user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    
    # Lead Qualification
    is_qualified = Column(Boolean, default=False, nullable=False)
    qualification_notes = Column(Text, nullable=True)
    
    # Contact Preferences
    preferred_contact_method = Column(String(50), nullable=True)  # email, phone, linkedin, etc.
    timezone = Column(String(50), nullable=True)
    best_contact_time = Column(String(100), nullable=True)
    
    # Lead Scoring and Analytics
    lead_score = Column(Integer, default=0, nullable=False)  # 0-100 scoring system
    last_contacted_at = Column(DateTime(timezone=True), nullable=True)
    next_follow_up_at = Column(DateTime(timezone=True), nullable=True)
    
    # Additional Information
    website = Column(String(255), nullable=True)
    linkedin_profile = Column(String(255), nullable=True)
    notes = Column(Text, nullable=True)
    tags = Column(Text, nullable=True)  # JSON string of tags
    
    # Location fields (added for scraping compatibility)
    address = Column(Text, nullable=True)
    city = Column(String(100), nullable=True)
    industry = Column(String(200), nullable=True)
    
    # Metadata
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    created_by_user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Relationships
    source = relationship("LeadSource", back_populates="leads")
    organization = relationship("Organization", back_populates="leads")
    team = relationship("Team", back_populates="leads")
    assigned_to = relationship("User", foreign_keys=[assigned_to_user_id], back_populates="assigned_leads")
    created_by = relationship("User", foreign_keys=[created_by_user_id], back_populates="created_leads")
    notes_history = relationship("LeadNote", back_populates="lead", cascade="all, delete-orphan")
    activities = relationship("LeadActivity", back_populates="lead", cascade="all, delete-orphan")
    
    # Business Relationship
    business = relationship("Business", back_populates="lead", uselist=False, cascade="all, delete-orphan")
    
    # Email Campaign Relationships
    email_sends = relationship("EmailSend", back_populates="lead", cascade="all, delete-orphan")
    email_responses = relationship("EmailResponse", back_populates="lead", cascade="all, delete-orphan")
    
    # Follow-up Relationships
    followups = relationship("FollowUp", back_populates="lead", cascade="all, delete-orphan")
    
    # Meeting Relationships
    meetings = relationship("Meeting", back_populates="lead", cascade="all, delete-orphan")
    
    # AI Relationships
    scores = relationship("LeadScore", back_populates="lead", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Lead(id={self.id}, name='{self.first_name} {self.last_name}', email='{self.email}', source='{self.email_source}', status='{self.status}')>"
    
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"
    
    @property
    def is_hot_lead(self):
        """Determine if this is a hot lead based on priority and score"""
        return self.priority in [LeadPriority.HIGH, LeadPriority.URGENT] or self.lead_score >= 80
    
    @property
    def days_since_created(self):
        """Calculate days since lead was created"""
        if self.created_at:
            # Ensure both datetimes are timezone-aware
            now = datetime.now(timezone.utc)
            created = self.created_at
            if created.tzinfo is None:
                created = created.replace(tzinfo=timezone.utc)
            return (now - created).days
        return 0
    
    @property
    def days_since_last_contact(self):
        """Calculate days since last contact"""
        if self.last_contacted_at:
            # Ensure both datetimes are timezone-aware
            now = datetime.now(timezone.utc)
            last_contact = self.last_contacted_at
            if last_contact.tzinfo is None:
                last_contact = last_contact.replace(tzinfo=timezone.utc)
            return (now - last_contact).days
        return None

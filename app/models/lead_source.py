from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base
import enum

class SourceType(str, enum.Enum):
    WEBSITE = "website"
    SOCIAL_MEDIA = "social_media"
    EMAIL_CAMPAIGN = "email_campaign"
    REFERRAL = "referral"
    COLD_OUTREACH = "cold_outreach"
    EVENT = "event"
    WEBINAR = "webinar"
    CONTENT_DOWNLOAD = "content_download"
    SEARCH_ENGINE = "search_engine"
    ADVERTISEMENT = "advertisement"
    PARTNER = "partner"
    TRADE_SHOW = "trade_show"
    DIRECT = "direct"
    OTHER = "other"

class LeadSource(Base):
    __tablename__ = "lead_sources"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)  # e.g., "Google Ads", "LinkedIn", "Website Contact Form"
    type = Column(Enum(SourceType), nullable=False, index=True)
    description = Column(Text, nullable=True)
    
    # Source Configuration
    is_active = Column(Boolean, default=True, nullable=False)
    tracking_code = Column(String(50), nullable=True, unique=True)  # UTM code or tracking identifier
    
    # Organization Assignment
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False, index=True)
    
    # Analytics
    total_leads = Column(Integer, default=0, nullable=False)
    qualified_leads = Column(Integer, default=0, nullable=False)
    conversion_rate = Column(Integer, default=0, nullable=False)  # Percentage
    
    # Cost Tracking (optional)
    cost_per_lead = Column(Integer, nullable=True)  # In cents
    monthly_cost = Column(Integer, nullable=True)  # In cents
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    created_by_user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Relationships
    organization = relationship("Organization", back_populates="lead_sources")
    created_by = relationship("User", back_populates="created_lead_sources")
    leads = relationship("Lead", back_populates="source")
    
    def __repr__(self):
        return f"<LeadSource(id={self.id}, name='{self.name}', type='{self.type}')>"
    
    @property
    def conversion_percentage(self):
        """Calculate conversion rate as percentage"""
        if self.total_leads > 0:
            return round((self.qualified_leads / self.total_leads) * 100, 2)
        return 0.0
    
    def update_stats(self):
        """Update lead statistics for this source"""
        # This would be called when leads are added/updated
        # Implementation would count related leads
        pass

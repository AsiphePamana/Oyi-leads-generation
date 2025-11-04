"""
Subscription Package Model
Defines different subscription tiers with feature access
"""

from sqlalchemy import Column, Integer, String, Boolean, Float, JSON, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base


class Package(Base):
    """Subscription package/plan model"""
    __tablename__ = "packages"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)  # Free Trial, Basic, Pro, Enterprise
    display_name = Column(String, nullable=False)
    description = Column(String)
    
    # Pricing
    price_monthly = Column(Float, default=0.0)
    price_yearly = Column(Float, default=0.0)
    
    # Trial settings
    is_trial = Column(Boolean, default=False)  # Is this a trial package?
    trial_duration_days = Column(Integer, default=14)  # Trial duration in days
    
    # Scraping Platform Access
    allow_google_maps = Column(Boolean, default=False)
    allow_linkedin = Column(Boolean, default=False)
    allow_facebook = Column(Boolean, default=False)
    
    # Quotas
    lead_generation_limit = Column(Integer, default=1000)
    email_sending_limit = Column(Integer, default=1000)
    team_members_limit = Column(Integer, default=1)
    campaigns_limit = Column(Integer, default=5)
    
    # AI Features
    ai_email_generation = Column(Boolean, default=True)
    ai_response_analysis = Column(Boolean, default=True)
    ai_lead_scoring = Column(Boolean, default=True)
    
    # Advanced Features
    allow_api_access = Column(Boolean, default=False)
    allow_webhooks = Column(Boolean, default=False)
    allow_custom_integrations = Column(Boolean, default=False)
    priority_support = Column(Boolean, default=False)
    dedicated_account_manager = Column(Boolean, default=False)
    white_label_options = Column(Boolean, default=False)
    
    # Additional features stored as JSON
    features = Column(JSON, default=dict)
    
    # Status
    is_active = Column(Boolean, default=True)
    is_default = Column(Boolean, default=False)  # Default package for new signups
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    price_history = relationship("PriceHistory", back_populates="package", cascade="all, delete-orphan")
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            "id": self.id,
            "name": self.name,
            "display_name": self.display_name,
            "description": self.description,
            "price_monthly": self.price_monthly,
            "price_yearly": self.price_yearly,
            "is_trial": self.is_trial,
            "trial_duration_days": self.trial_duration_days,
            "scraping_platforms": {
                "google_maps": self.allow_google_maps,
                "linkedin": self.allow_linkedin,
                "facebook": self.allow_facebook
            },
            "quotas": {
                "lead_generation_limit": self.lead_generation_limit,
                "email_sending_limit": self.email_sending_limit,
                "team_members_limit": self.team_members_limit,
                "campaigns_limit": self.campaigns_limit
            },
            "ai_features": {
                "email_generation": self.ai_email_generation,
                "response_analysis": self.ai_response_analysis,
                "lead_scoring": self.ai_lead_scoring
            },
            "advanced_features": {
                "api_access": self.allow_api_access,
                "webhooks": self.allow_webhooks,
                "custom_integrations": self.allow_custom_integrations,
                "priority_support": self.priority_support,
                "dedicated_account_manager": self.dedicated_account_manager,
                "white_label_options": self.white_label_options
            },
            "is_active": self.is_active,
            "is_default": self.is_default,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }

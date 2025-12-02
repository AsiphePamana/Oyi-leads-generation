from sqlalchemy import Column, Integer, String, Text, ForeignKey, Boolean, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base
from sqlalchemy.dialects.postgresql import JSONB

class Business(Base):
    """
    Business model for storing business data from scraping sources
    Used as an extension for Lead model, linked via lead_id
    """
    __tablename__ = "businesses"

    id = Column(Integer, primary_key=True, index=True)
    
    # Link to Lead (parent)
    lead_id = Column(Integer, ForeignKey("leads.id"), nullable=False, index=True)
    
    # Business Information
    business_name = Column(String(255), nullable=False, index=True)
    address = Column(Text, nullable=True)
    phone = Column(String(30), nullable=True)
    website = Column(String(255), nullable=True)
    
    # Location Data
    latitude = Column(String(20), nullable=True)
    longitude = Column(String(20), nullable=True)
    city = Column(String(100), nullable=True)
    state = Column(String(50), nullable=True)
    country = Column(String(50), nullable=True)
    postal_code = Column(String(20), nullable=True)
    
    # Business Details
    category = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)
    rating = Column(String(10), nullable=True)
    review_count = Column(Integer, nullable=True)
    price_level = Column(String(10), nullable=True)  # $, $$, $$$, etc.
    
    # Social Media
    facebook_url = Column(String(255), nullable=True)
    twitter_url = Column(String(255), nullable=True)
    instagram_url = Column(String(255), nullable=True)
    linkedin_url = Column(String(255), nullable=True)
    
    # Source Information
    source = Column(String(50), nullable=True)  # google_maps, yelp, etc.
    source_id = Column(String(100), nullable=True)  # ID from the source
    source_url = Column(String(500), nullable=True)
    
    # Raw Data
    raw_data = Column(JSONB, nullable=True)  # Raw JSON data from scraping
    
    # Metadata
    is_verified = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Relationships
    lead = relationship("Lead", back_populates="business")

    def __repr__(self):
        return f"<Business(id={self.id}, name='{self.business_name}', lead_id={self.lead_id})>"

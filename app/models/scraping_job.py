from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, Float, ForeignKey, Enum, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime, timezone
import enum

from app.core.database import Base


class ScrapingSource(str, enum.Enum):
    GOOGLE_MAPS = "google_maps"
    LINKEDIN = "linkedin"
    FACEBOOK = "facebook"
    INSTAGRAM = "instagram"
    TWITTER = "twitter"
    YELLOW_PAGES = "yellow_pages"
    YELP = "yelp"
    CUSTOM_WEBSITE = "custom_website"


class ScrapingStatus(str, enum.Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    PAUSED = "paused"


class ScrapingJob(Base):
    """Model for tracking lead scraping jobs"""
    
    __tablename__ = "scraping_jobs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False, index=True)
    
    # Job details
    name = Column(String(255), nullable=False)
    description = Column(Text)
    source = Column(Enum(ScrapingSource), nullable=False, index=True)
    status = Column(Enum(ScrapingStatus), default=ScrapingStatus.PENDING, index=True)
    
    # Search parameters
    search_query = Column(String(500), nullable=False)
    location = Column(String(255))
    industry = Column(String(100))
    company_size_min = Column(Integer)
    company_size_max = Column(Integer)
    
    # Advanced filters (JSON)
    filters = Column(JSON)  # Additional search filters
    
    # Results
    total_found = Column(Integer, default=0)
    total_scraped = Column(Integer, default=0)
    total_processed = Column(Integer, default=0)
    total_leads_created = Column(Integer, default=0)
    
    # Progress tracking
    progress_percentage = Column(Float, default=0.0)
    current_page = Column(Integer, default=1)
    total_pages = Column(Integer)
    
    # Error handling
    error_message = Column(Text)
    retry_count = Column(Integer, default=0)
    max_retries = Column(Integer, default=3)
    
    # Rate limiting
    requests_per_minute = Column(Integer, default=30)
    delay_between_requests = Column(Float, default=2.0)  # seconds
    
    # AI enhancement
    ai_enhancement_enabled = Column(Boolean, default=True)
    ai_validation_enabled = Column(Boolean, default=True)
    ai_enrichment_enabled = Column(Boolean, default=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    started_at = Column(DateTime(timezone=True))
    completed_at = Column(DateTime(timezone=True))
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="scraping_jobs")
    organization = relationship("Organization", back_populates="scraping_jobs")
    scraped_leads = relationship("ScrapedLead", back_populates="scraping_job", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<ScrapingJob(id={self.id}, name='{self.name}', source={self.source}, status={self.status})>"
    
    def mark_started(self):
        """Mark job as started"""
        self.status = ScrapingStatus.RUNNING
        self.started_at = datetime.now(timezone.utc)
    
    def mark_completed(self):
        """Mark job as completed"""
        self.status = ScrapingStatus.COMPLETED
        self.completed_at = datetime.now(timezone.utc)
        self.progress_percentage = 100.0
    
    def mark_failed(self, error_message: str):
        """Mark job as failed"""
        self.status = ScrapingStatus.FAILED
        self.completed_at = datetime.now(timezone.utc)
        self.error_message = error_message
    
    def update_progress(self, current: int, total: int):
        """Update job progress"""
        if total > 0:
            self.progress_percentage = (current / total) * 100
        self.current_page = current
        self.total_pages = total
    
    def can_retry(self) -> bool:
        """Check if job can be retried"""
        return self.retry_count < self.max_retries and self.status == ScrapingStatus.FAILED


class ScrapedLead(Base):
    """Model for storing scraped lead data before processing"""
    
    __tablename__ = "scraped_leads"
    
    id = Column(Integer, primary_key=True, index=True)
    scraping_job_id = Column(Integer, ForeignKey("scraping_jobs.id"), nullable=False, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id"), nullable=True, index=True)  # After processing
    
    # Raw scraped data
    raw_data = Column(JSON, nullable=False)  # Original scraped data
    
    # Extracted fields
    company_name = Column(String(255))
    contact_name = Column(String(255))
    email = Column(String(255), index=True)
    phone = Column(String(50))
    website = Column(String(500))
    address = Column(Text)
    city = Column(String(100))
    state = Column(String(100))
    country = Column(String(100))
    postal_code = Column(String(20))
    
    # Business details
    industry = Column(String(100))
    business_type = Column(String(100))
    description = Column(Text)
    employee_count = Column(String(50))
    revenue = Column(String(50))
    
    # Social media
    linkedin_url = Column(String(500))
    facebook_url = Column(String(500))
    twitter_url = Column(String(500))
    instagram_url = Column(String(500))
    
    # Scraping metadata
    source_url = Column(String(1000))
    scraping_source = Column(Enum(ScrapingSource), nullable=False)
    
    # AI processing
    ai_processed = Column(Boolean, default=False)
    ai_validation_score = Column(Float)  # 0-100 validation score
    ai_enrichment_data = Column(JSON)  # AI-enhanced data
    ai_quality_score = Column(Float)  # 0-100 quality score
    
    # Processing status
    is_processed = Column(Boolean, default=False)
    is_duplicate = Column(Boolean, default=False)
    duplicate_of_lead_id = Column(Integer, ForeignKey("leads.id"))
    
    # Quality metrics
    data_completeness = Column(Float)  # 0-100 percentage of fields filled
    confidence_score = Column(Float)  # 0-100 confidence in data accuracy
    
    # Timestamps
    scraped_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    processed_at = Column(DateTime(timezone=True))
    
    # Relationships
    scraping_job = relationship("ScrapingJob", back_populates="scraped_leads")
    lead = relationship("Lead", foreign_keys=[lead_id])
    duplicate_of_lead = relationship("Lead", foreign_keys=[duplicate_of_lead_id])
    
    def __repr__(self):
        return f"<ScrapedLead(id={self.id}, company='{self.company_name}', email='{self.email}')>"
    
    def mark_processed(self, lead_id: int = None):
        """Mark scraped lead as processed"""
        self.is_processed = True
        self.processed_at = datetime.now(timezone.utc)
        if lead_id:
            self.lead_id = lead_id
    
    def mark_duplicate(self, duplicate_of_lead_id: int):
        """Mark as duplicate of existing lead"""
        self.is_duplicate = True
        self.duplicate_of_lead_id = duplicate_of_lead_id
        self.processed_at = datetime.now(timezone.utc)
    
    def calculate_completeness(self) -> float:
        """Calculate data completeness percentage"""
        fields = [
            self.company_name, self.contact_name, self.email, self.phone,
            self.website, self.address, self.city, self.industry
        ]
        filled_fields = sum(1 for field in fields if field and field.strip())
        completeness = (filled_fields / len(fields)) * 100
        self.data_completeness = completeness
        return completeness


class ScrapingQuota(Base):
    """Model for tracking scraping quotas and usage"""
    
    __tablename__ = "scraping_quotas"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False, index=True)
    
    # Quota limits
    monthly_scraping_limit = Column(Integer, default=1000)
    daily_scraping_limit = Column(Integer, default=100)
    
    # Current usage
    monthly_usage = Column(Integer, default=0)
    daily_usage = Column(Integer, default=0)
    
    # Reset dates
    monthly_reset_date = Column(DateTime(timezone=True))
    daily_reset_date = Column(DateTime(timezone=True))
    
    # Source-specific limits
    google_maps_limit = Column(Integer, default=500)
    linkedin_limit = Column(Integer, default=300)
    facebook_limit = Column(Integer, default=200)
    
    # Source usage
    google_maps_usage = Column(Integer, default=0)
    linkedin_usage = Column(Integer, default=0)
    facebook_usage = Column(Integer, default=0)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="scraping_quotas")
    organization = relationship("Organization", back_populates="scraping_quotas")
    
    def __repr__(self):
        return f"<ScrapingQuota(user_id={self.user_id}, monthly={self.monthly_usage}/{self.monthly_scraping_limit})>"
    
    def can_scrape(self, count: int = 1) -> bool:
        """Check if user can perform scraping"""
        return (
            self.monthly_usage + count <= self.monthly_scraping_limit and
            self.daily_usage + count <= self.daily_scraping_limit
        )
    
    def increment_usage(self, count: int = 1, source: ScrapingSource = None):
        """Increment usage counters"""
        self.monthly_usage += count
        self.daily_usage += count
        
        # Increment source-specific usage
        if source == ScrapingSource.GOOGLE_MAPS:
            self.google_maps_usage += count
        elif source == ScrapingSource.LINKEDIN:
            self.linkedin_usage += count
        elif source == ScrapingSource.FACEBOOK:
            self.facebook_usage += count
    
    def reset_daily_usage(self):
        """Reset daily usage counters"""
        self.daily_usage = 0
        self.google_maps_usage = 0
        self.linkedin_usage = 0
        self.facebook_usage = 0
        self.daily_reset_date = datetime.now(timezone.utc)
    
    def reset_monthly_usage(self):
        """Reset monthly usage counters"""
        self.monthly_usage = 0
        self.monthly_reset_date = datetime.now(timezone.utc)
        self.reset_daily_usage()  # Also reset daily

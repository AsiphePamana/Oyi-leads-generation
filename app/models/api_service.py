"""
API Service Models for tracking external API usage and quotas
"""
from sqlalchemy import Column, Integer, String, Boolean, Date, DateTime, Float, JSON
from sqlalchemy.sql import func
from app.core.database import Base


class APIService(Base):
    """
    Model to track external API services and their usage quotas
    """
    __tablename__ = "api_services"

    id = Column(Integer, primary_key=True, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Service identification
    service_name = Column(String(100), unique=True, nullable=False, index=True)
    service_type = Column(String(50), nullable=False)  # email, ai, scraping, scheduling
    display_name = Column(String(100), nullable=False)
    description = Column(String(255))
    icon = Column(String(50))  # Icon name or emoji
    
    # Quota configuration
    monthly_quota = Column(Integer, nullable=False, default=0)
    current_usage = Column(Integer, nullable=False, default=0)
    
    # Billing information
    billing_period_start = Column(Date, nullable=False)
    billing_period_end = Column(Date, nullable=False)
    cost_per_unit = Column(Float, default=0.0)
    currency = Column(String(10), default="USD")
    
    # Status tracking
    is_active = Column(Boolean, default=True)
    is_configured = Column(Boolean, default=False)
    status = Column(String(20), default="healthy")  # healthy, warning, critical, inactive
    
    # Provider information
    provider_name = Column(String(100))
    provider_dashboard_url = Column(String(255))
    api_key_last_four = Column(String(10))  # Last 4 chars of API key for display
    
    # Metadata
    last_synced_at = Column(DateTime(timezone=True), server_default=func.now())
    last_reset_at = Column(DateTime(timezone=True))
    
    # Additional configuration (JSON for flexibility)
    config = Column(JSON, default={})
    
    # Alert settings
    warning_threshold = Column(Integer, default=80)  # Percentage
    critical_threshold = Column(Integer, default=95)  # Percentage

    def __repr__(self):
        return f"<APIService {self.service_name}: {self.current_usage}/{self.monthly_quota}>"

    @property
    def usage_percentage(self) -> float:
        """Calculate usage percentage"""
        if self.monthly_quota == 0:
            return 0.0
        return round((self.current_usage / self.monthly_quota) * 100, 2)

    @property
    def remaining_quota(self) -> int:
        """Calculate remaining quota"""
        return max(0, self.monthly_quota - self.current_usage)

    @property
    def estimated_cost(self) -> float:
        """Calculate estimated cost for current usage"""
        return round(self.current_usage * self.cost_per_unit, 2)

    def update_status(self):
        """Update service status based on usage percentage"""
        if not self.is_active or not self.is_configured:
            self.status = "inactive"
        elif self.usage_percentage >= self.critical_threshold:
            self.status = "critical"
        elif self.usage_percentage >= self.warning_threshold:
            self.status = "warning"
        else:
            self.status = "healthy"

    def increment_usage(self, amount: int = 1):
        """Increment usage counter"""
        self.current_usage += amount
        self.update_status()

    def can_make_request(self) -> bool:
        """Check if service has remaining quota"""
        return self.is_active and self.is_configured and self.current_usage < self.monthly_quota


class APIUsageDailySummary(Base):
    """
    Daily aggregated API usage statistics
    """
    __tablename__ = "api_usage_daily_summary"

    id = Column(Integer, primary_key=True, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    service_id = Column(Integer, nullable=False, index=True)
    service_name = Column(String(100), nullable=False, index=True)
    date = Column(Date, nullable=False, index=True)
    
    # Usage metrics
    total_requests = Column(Integer, default=0)
    successful_requests = Column(Integer, default=0)
    failed_requests = Column(Integer, default=0)
    
    # Performance metrics
    average_response_time_ms = Column(Float, default=0.0)
    total_cost = Column(Float, default=0.0)
    
    # Error tracking
    error_rate = Column(Float, default=0.0)  # Percentage
    errors_json = Column(JSON, default=[])  # List of error types and counts

    def __repr__(self):
        return f"<APIUsageDailySummary {self.service_name} on {self.date}: {self.total_requests} requests>"

    @property
    def success_rate(self) -> float:
        """Calculate success rate percentage"""
        if self.total_requests == 0:
            return 100.0
        return round((self.successful_requests / self.total_requests) * 100, 2)

import os
from typing import List
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Application
    APP_NAME: str = "Oyi Lead Generator"
    DEBUG: bool = False
    
    # Database
    DATABASE_URL: str = os.getenv("DATABASE_URL", "postgresql://oyi_leads_user:OyiLeads2025!Secure@localhost:5432/oyi_leads_db")
    
    # Security
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-secret-key-change-this-in-production")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # CORS
    ALLOWED_HOSTS: List[str] = [
        "http://localhost:3000", 
        "http://127.0.0.1:3000",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
        "http://127.0.0.1:51843",
        "*"  # Allow all origins for development
    ]
    
    # Redis (for Celery)
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    
    # Email Configuration
    SMTP_HOST: str = os.getenv("SMTP_HOST", "smtp.gmail.com")
    SMTP_PORT: int = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USERNAME: str = os.getenv("SMTP_USERNAME", "")
    SMTP_PASSWORD: str = os.getenv("SMTP_PASSWORD", "")
    SMTP_USE_TLS: bool = os.getenv("SMTP_USE_TLS", "true").lower() == "true"
    SMTP_USE_SSL: bool = os.getenv("SMTP_USE_SSL", "false").lower() == "true"
    
    # Email Settings
    EMAIL_FROM_NAME: str = os.getenv("EMAIL_FROM_NAME", "Oyi Lead Generator")
    EMAIL_FROM_ADDRESS: str = os.getenv("EMAIL_FROM_ADDRESS", "")
    EMAIL_REPLY_TO: str = os.getenv("EMAIL_REPLY_TO", "")
    
    # Email Rate Limiting
    EMAIL_RATE_LIMIT_PER_MINUTE: int = int(os.getenv("EMAIL_RATE_LIMIT_PER_MINUTE", "30"))
    EMAIL_RATE_LIMIT_PER_HOUR: int = int(os.getenv("EMAIL_RATE_LIMIT_PER_HOUR", "500"))
    EMAIL_RATE_LIMIT_PER_DAY: int = int(os.getenv("EMAIL_RATE_LIMIT_PER_DAY", "2000"))
    
    # Email Tracking
    EMAIL_TRACKING_DOMAIN: str = os.getenv("EMAIL_TRACKING_DOMAIN", "localhost:8000")
    EMAIL_TRACKING_ENABLED: bool = os.getenv("EMAIL_TRACKING_ENABLED", "true").lower() == "true"
    
    # AI Configuration
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4")
    OPENAI_MAX_TOKENS: int = int(os.getenv("OPENAI_MAX_TOKENS", "2000"))
    OPENAI_TEMPERATURE: float = float(os.getenv("OPENAI_TEMPERATURE", "0.7"))
    
    # AI Features
    AI_EMAIL_GENERATION_ENABLED: bool = os.getenv("AI_EMAIL_GENERATION_ENABLED", "true").lower() == "true"
    AI_RESPONSE_ANALYSIS_ENABLED: bool = os.getenv("AI_RESPONSE_ANALYSIS_ENABLED", "true").lower() == "true"
    AI_LEAD_SCORING_ENABLED: bool = os.getenv("AI_LEAD_SCORING_ENABLED", "true").lower() == "true"
    
    # AI Rate Limiting
    AI_REQUESTS_PER_MINUTE: int = int(os.getenv("AI_REQUESTS_PER_MINUTE", "60"))
    AI_REQUESTS_PER_HOUR: int = int(os.getenv("AI_REQUESTS_PER_HOUR", "1000"))
    AI_REQUESTS_PER_DAY: int = int(os.getenv("AI_REQUESTS_PER_DAY", "10000"))
    
    # Lead Scraping Configuration
    SCRAPING_ENABLED: bool = os.getenv("SCRAPING_ENABLED", "true").lower() == "true"
    GOOGLE_MAPS_API_KEY: str = os.getenv("GOOGLE_MAPS_API_KEY", "")
    LINKEDIN_API_KEY: str = os.getenv("LINKEDIN_API_KEY", "")
    FACEBOOK_API_KEY: str = os.getenv("FACEBOOK_API_KEY", "")
    
    # Scraping Rate Limits
    SCRAPING_REQUESTS_PER_MINUTE: int = int(os.getenv("SCRAPING_REQUESTS_PER_MINUTE", "30"))
    SCRAPING_REQUESTS_PER_HOUR: int = int(os.getenv("SCRAPING_REQUESTS_PER_HOUR", "500"))
    SCRAPING_REQUESTS_PER_DAY: int = int(os.getenv("SCRAPING_REQUESTS_PER_DAY", "2000"))
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()

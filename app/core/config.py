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
    
    # Redis (for Celery & Caching)
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    
    # Celery Configuration
    CELERY_BROKER_URL: str = os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/0")
    CELERY_RESULT_BACKEND: str = os.getenv("CELERY_RESULT_BACKEND", "redis://localhost:6379/0")
    CELERY_TASK_SERIALIZER: str = "json"
    CELERY_RESULT_SERIALIZER: str = "json"
    CELERY_ACCEPT_CONTENT: List[str] = ["json"]
    CELERY_TIMEZONE: str = "UTC"
    CELERY_ENABLE_UTC: bool = True
    CELERY_TASK_TRACK_STARTED: bool = True
    CELERY_TASK_TIME_LIMIT: int = 30 * 60  # 30 minutes
    CELERY_TASK_SOFT_TIME_LIMIT: int = 25 * 60  # 25 minutes
    CELERY_RESULT_EXPIRES: int = 3600  # 1 hour
    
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
    
    # Frontend URL (for email links)
    FRONTEND_URL: str = os.getenv("FRONTEND_URL", "http://localhost:3000")
    
    # Email Tracking
    EMAIL_TRACKING_DOMAIN: str = os.getenv("EMAIL_TRACKING_DOMAIN", "localhost:8000")
    EMAIL_TRACKING_ENABLED: bool = os.getenv("EMAIL_TRACKING_ENABLED", "true").lower() == "true"
    
    # IMAP Configuration (for response analysis)
    IMAP_HOST: str = os.getenv("IMAP_HOST", "imap.gmail.com")
    IMAP_PORT: int = int(os.getenv("IMAP_PORT", "993"))
    IMAP_USERNAME: str = os.getenv("IMAP_USERNAME", "")
    IMAP_PASSWORD: str = os.getenv("IMAP_PASSWORD", "")
    IMAP_USE_SSL: bool = os.getenv("IMAP_USE_SSL", "true").lower() == "true"
    IMAP_POLL_INTERVAL: int = int(os.getenv("IMAP_POLL_INTERVAL", "900"))  # 15 minutes
    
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
    
    # Meeting Scheduling (Calendly)
    CALENDLY_API_KEY: str = os.getenv("CALENDLY_API_KEY", "")
    CALENDLY_USER_URI: str = os.getenv("CALENDLY_USER_URI", "")
    CALENDLY_WEBHOOK_SECRET: str = os.getenv("CALENDLY_WEBHOOK_SECRET", "")
    CALENDLY_EVENT_TYPE_URI: str = os.getenv("CALENDLY_EVENT_TYPE_URI", "")
    
    # Lead Scraping Configuration
    SCRAPING_ENABLED: bool = os.getenv("SCRAPING_ENABLED", "true").lower() == "true"
    
    # Apify (for Google Maps, LinkedIn & Facebook scraping)
    APIFY_API_KEY: str = os.getenv("APIFY_API_KEY", "")
    APIFY_API_KEY_SECONDARY: str = os.getenv("APIFY_API_KEY_SECONDARY", "")
    APIFY_GOOGLE_MAPS_ACTOR_ID: str = os.getenv("APIFY_GOOGLE_MAPS_ACTOR_ID", "nwua9Gu5YrADL7ZDj")
    APIFY_LINKEDIN_ACTOR_ID: str = os.getenv("APIFY_LINKEDIN_ACTOR_ID", "apify/linkedin-profile-scraper")
    APIFY_FACEBOOK_ACTOR_ID: str = os.getenv("APIFY_FACEBOOK_ACTOR_ID", "apify/facebook-pages-scraper")
    
    # Scraping Feature Flags
    LINKEDIN_SCRAPING_ENABLED: bool = os.getenv("LINKEDIN_SCRAPING_ENABLED", "true").lower() == "true"
    FACEBOOK_SCRAPING_ENABLED: bool = os.getenv("FACEBOOK_SCRAPING_ENABLED", "true").lower() == "true"
    
    # Hunter.io (for email verification & finding)
    HUNTER_IO_API_KEY: str = os.getenv("HUNTER_IO_API_KEY", "")
    
    # Google Places API (for lead scraping)
    GOOGLE_PLACES_API_KEY: str = os.getenv("GOOGLE_PLACES_API_KEY", "")
    GOOGLE_PLACES_ENABLED: bool = os.getenv("GOOGLE_PLACES_ENABLED", "true").lower() == "true"
    
    # Legacy API keys (deprecated - use Apify instead)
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

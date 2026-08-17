import os
from typing import List
from pydantic_settings import BaseSettings
from pydantic import field_validator

class Settings(BaseSettings):
    # Application
    APP_NAME: str = "Oyi Lead Generator"
    DEBUG: bool = False
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    
    # Database
    DATABASE_URL: str = os.getenv("DATABASE_URL", "postgresql://user:password@localhost:5432/oyi_db")
    
    # Security
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-secret-key-change-this-in-production")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440  # 24 hours - sliding session (extends on each API call)
    
    # CORS
    ALLOWED_ORIGINS: str = os.getenv(
        "ALLOWED_ORIGINS", 
        "https://oyi-frontend-v2r6.onrender.com,http://localhost:3000,http://localhost:3001,http://localhost:5173,http://127.0.0.1:3000,http://127.0.0.1:3001,http://127.0.0.1:5173,http://192.168.0.177:3000,http://192.168.0.177:3001,http://192.168.0.177:5173,http://192.168.0.137:3000,http://192.168.0.137:3001,http://192.168.0.137:5173,http://192.168.0.240:3000,http://192.168.0.240:3001,http://192.168.0.240:5173,http://192.168.0.145:3000,http://192.168.0.145:3001,http://192.168.0.145:5173"
    )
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
    # Fall back to REDIS_URL rather than to localhost: deployments that set only
    # REDIS_URL would otherwise point the workers at a broker of their own while
    # the API published to the real one, and nothing would ever be consumed.
    CELERY_BROKER_URL: str = os.getenv("CELERY_BROKER_URL") or os.getenv("REDIS_URL", "redis://localhost:6379/0")
    CELERY_RESULT_BACKEND: str = os.getenv("CELERY_RESULT_BACKEND") or os.getenv("REDIS_URL", "redis://localhost:6379/0")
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
    EMAIL_FROM_ADDRESS: str = os.getenv("EMAIL_FROM_ADDRESS", "noreply@yourdomain.com")
    EMAIL_REPLY_TO: str = os.getenv("EMAIL_REPLY_TO", "")
    
    # System SMTP (for system-generated emails)
    SYSTEM_SMTP_HOST: str = os.getenv("SYSTEM_SMTP_HOST", "smtp.gmail.com")
    SYSTEM_SMTP_PORT: int = int(os.getenv("SYSTEM_SMTP_PORT", "587"))
    SYSTEM_SMTP_USERNAME: str = os.getenv("SYSTEM_SMTP_USERNAME", "")
    SYSTEM_SMTP_PASSWORD: str = os.getenv("SYSTEM_SMTP_PASSWORD", "")
    SYSTEM_SMTP_USE_TLS: bool = os.getenv("SYSTEM_SMTP_USE_TLS", "true").lower() == "true"
    SYSTEM_SMTP_USE_SSL: bool = os.getenv("SYSTEM_SMTP_USE_SSL", "false").lower() == "true"
    
    # Contact Emails (displayed to users)
    SALES_CONTACT_EMAIL: str = os.getenv("SALES_CONTACT_EMAIL", "sales@yourdomain.com")
    SUPPORT_EMAIL: str = os.getenv("SUPPORT_EMAIL", "support@yourdomain.com")
    
    # Admin Notification Recipients
    SALES_EMAIL: str = os.getenv("SALES_EMAIL", "sales@yourdomain.com")
    ADMIN_NOTIFICATION_EMAILS: str = os.getenv("ADMIN_NOTIFICATION_EMAILS", "admin@yourdomain.com")
    
    @property
    def admin_notification_emails_list(self) -> List[str]:
        """Parse comma-separated admin notification emails into a list"""
        return [email.strip() for email in self.ADMIN_NOTIFICATION_EMAILS.split(",") if email.strip()]
    
    # Email Rate Limiting
    EMAIL_RATE_LIMIT_PER_MINUTE: int = int(os.getenv("EMAIL_RATE_LIMIT_PER_MINUTE", "30"))
    EMAIL_RATE_LIMIT_PER_HOUR: int = int(os.getenv("EMAIL_RATE_LIMIT_PER_HOUR", "500"))
    EMAIL_RATE_LIMIT_PER_DAY: int = int(os.getenv("EMAIL_RATE_LIMIT_PER_DAY", "2000"))
    
    # Frontend URL (for email links)
    FRONTEND_URL: str = os.getenv("FRONTEND_URL", "http://localhost:3000")
    
    # Password Encryption
    ENCRYPTION_SECRET_KEY: str = os.getenv("ENCRYPTION_SECRET_KEY", "default-secret-key-change-in-production")
    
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
    # Facebook scraping now uses Apify exclusively
    APIFY_API_KEY: str = os.getenv("APIFY_API_KEY", "")
    APIFY_API_KEY_SECONDARY: str = os.getenv("APIFY_API_KEY_SECONDARY", "")
    APIFY_GOOGLE_MAPS_ACTOR_ID: str = os.getenv("APIFY_GOOGLE_MAPS_ACTOR_ID", "nwua9Gu5YrADL7ZDj")
    # Working LinkedIn actor - Profile URL based scraper
    APIFY_LINKEDIN_ACTOR_ID: str = os.getenv("APIFY_LINKEDIN_ACTOR_ID", "2SyF0bVxmgGr8IVCZ")
    APIFY_FACEBOOK_ACTOR_ID: str = os.getenv("APIFY_FACEBOOK_ACTOR_ID", "apify/facebook-pages-scraper")
    
    # Scraping Feature Flags
    LINKEDIN_SCRAPING_ENABLED: bool = os.getenv("LINKEDIN_SCRAPING_ENABLED", "true").lower() == "true"
    # Facebook scraping disabled due to blocking issues - use Facebook Graph API instead
    FACEBOOK_SCRAPING_ENABLED: bool = os.getenv("FACEBOOK_SCRAPING_ENABLED", "false").lower() == "true"
    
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
        extra = "ignore"  # Ignore extra environment variables from Docker

settings = Settings()

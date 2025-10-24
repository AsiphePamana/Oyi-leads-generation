"""
Initialize API Monitoring Services
Automatically configure API services based on .env configuration
"""

import sys
import os
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from datetime import datetime, timezone, timedelta
from sqlalchemy.orm import Session
from app.core.database import engine, SessionLocal
from app.core.config import settings
from app.models.api_usage import APIProvider, APIQuota, UsageStatus
from app.core.database import Base

def init_db():
    """Create tables"""
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("✅ Tables created successfully")

def initialize_api_quotas(db: Session):
    """Initialize API quotas from environment variables"""
    
    print("\n🔧 Initializing API quotas from environment...")
    
    # Configuration for each API provider
    providers_config = [
        {
            "provider": APIProvider.OPENAI,
            "api_key": getattr(settings, 'OPENAI_API_KEY', ''),
            "monthly_limit": getattr(settings, 'AI_REQUESTS_PER_DAY', 10000) * 30,  # Daily * 30
            "daily_limit": getattr(settings, 'AI_REQUESTS_PER_DAY', 10000),
            "notify_at_percentage": 80,
        },
        {
            "provider": APIProvider.APIFY_GOOGLE_MAPS,
            "api_key": getattr(settings, 'APIFY_API_KEY', ''),
            "monthly_limit": getattr(settings, 'SCRAPING_REQUESTS_PER_DAY', 2000) * 30,  # Daily * 30
            "daily_limit": getattr(settings, 'SCRAPING_REQUESTS_PER_DAY', 2000),
            "notify_at_percentage": 80,
        },
        {
            "provider": APIProvider.APIFY_LINKEDIN,
            "api_key": getattr(settings, 'APIFY_API_KEY', ''),
            "monthly_limit": getattr(settings, 'SCRAPING_REQUESTS_PER_DAY', 2000) * 30,
            "daily_limit": getattr(settings, 'SCRAPING_REQUESTS_PER_DAY', 2000),
            "notify_at_percentage": 80,
        },
        {
            "provider": APIProvider.APIFY_FACEBOOK,
            "api_key": getattr(settings, 'APIFY_API_KEY', ''),
            "monthly_limit": getattr(settings, 'SCRAPING_REQUESTS_PER_DAY', 2000) * 30,
            "daily_limit": getattr(settings, 'SCRAPING_REQUESTS_PER_DAY', 2000),
            "notify_at_percentage": 80,
        },
        {
            "provider": APIProvider.HUNTER_IO,
            "api_key": getattr(settings, 'HUNTER_IO_API_KEY', ''),
            "monthly_limit": 500,  # Default free tier
            "daily_limit": 50,
            "notify_at_percentage": 80,
        },
    ]
    
    for config in providers_config:
        provider = config["provider"]
        api_key = config["api_key"]
        
        # Check if quota already exists
        quota = db.query(APIQuota).filter(APIQuota.provider == provider).first()
        
        # Determine if service is configured (has API key)
        is_configured = bool(api_key and api_key.strip() and not api_key.startswith('your-') and not api_key.startswith('sk-your-'))
        
        if not quota:
            # Create new quota
            quota = APIQuota(
                provider=provider,
                api_key=api_key or f"not_configured_{provider.value}",
                monthly_limit=config["monthly_limit"],
                daily_limit=config.get("daily_limit"),
                current_month_usage=0.0,
                current_day_usage=0.0,
                last_reset_date=datetime.now(timezone.utc),
                next_reset_date=datetime.now(timezone.utc) + timedelta(days=30),
                status=UsageStatus.NORMAL,
                notify_at_percentage=config.get("notify_at_percentage", 80),
                is_active=is_configured,
            )
            db.add(quota)
            print(f"  ✅ Created quota for {provider.value} {'✓ Configured' if is_configured else '✗ Not configured'}")
        else:
            # Update existing quota
            quota.api_key = api_key or f"not_configured_{provider.value}"
            quota.monthly_limit = config["monthly_limit"]
            quota.daily_limit = config.get("daily_limit")
            quota.is_active = is_configured
            quota.notify_at_percentage = config.get("notify_at_percentage", 80)
            print(f"  ✅ Updated quota for {provider.value} {'✓ Configured' if is_configured else '✗ Not configured'}")
    
    db.commit()
    print("\n✅ API quotas initialized successfully!")

def display_summary(db: Session):
    """Display summary of configured APIs"""
    print("\n" + "="*60)
    print("API MONITORING SETUP SUMMARY")
    print("="*60)
    
    quotas = db.query(APIQuota).all()
    
    configured_count = sum(1 for q in quotas if q.is_active)
    
    print(f"\n📊 Total API Services: {len(quotas)}")
    print(f"✅ Configured: {configured_count}")
    print(f"⚠️  Not Configured: {len(quotas) - configured_count}")
    
    print("\n" + "-"*60)
    print(f"{'Provider':<25} {'Status':<15} {'Monthly Limit':<15}")
    print("-"*60)
    
    for quota in quotas:
        status = "✓ Active" if quota.is_active else "✗ Inactive"
        status_color = status
        print(f"{quota.provider.value:<25} {status_color:<15} {quota.monthly_limit:<15.0f}")
    
    print("-"*60)
    
    print("\n💡 NEXT STEPS:")
    if configured_count < len(quotas):
        print("  1. Add missing API keys to your .env file:")
        for quota in quotas:
            if not quota.is_active:
                if quota.provider == APIProvider.OPENAI:
                    print(f"     - OPENAI_API_KEY=your-openai-key")
                elif quota.provider == APIProvider.APIFY_GOOGLE_MAPS:
                    print(f"     - APIFY_API_KEY=your-apify-key")
                elif quota.provider == APIProvider.HUNTER_IO:
                    print(f"     - HUNTER_IO_API_KEY=your-hunter-key")
        print("  2. Restart the application")
        print("  3. Re-run this script to update configuration")
    else:
        print("  ✅ All API services are configured!")
        print("  📊 View monitoring at: http://localhost:3000/super-admin/api-usage")
    
    print("\n" + "="*60)

def main():
    """Main initialization function"""
    print("\n🚀 API Usage Monitoring Initialization")
    print("="*60)
    
    # Create database tables
    init_db()
    
    # Create database session
    db = SessionLocal()
    
    try:
        # Initialize API quotas
        initialize_api_quotas(db)
        
        # Display summary
        display_summary(db)
        
        print("\n✅ Initialization complete!")
        print("\n📍 Access the monitoring dashboard at:")
        print("   http://localhost:3000/super-admin/api-usage\n")
        
    except Exception as e:
        print(f"\n❌ Error during initialization: {str(e)}")
        db.rollback()
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    main()

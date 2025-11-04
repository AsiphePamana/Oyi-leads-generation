"""
Seed Default Packages
Creates the default subscription packages in the database
"""

import sys
import os
from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.models.package import Package

def seed_packages(force=False):
    """Create default packages if they don't exist"""
    db: Session = SessionLocal()
    
    try:
        # Check if packages already exist
        existing_count = db.query(Package).count()
        if existing_count > 0 and not force:
            print(f"✅ Packages already exist ({existing_count} packages found)")
            return existing_count
        
        print("🌱 Seeding default packages...")
        
        # Define default packages
        packages = [
            {
                "name": "starter",
                "display_name": "Starter",
                "description": "Perfect for individuals and small teams getting started with lead generation",
                "price_monthly": 29.99,
                "price_yearly": 299.99,
                "is_trial": False,
                "trial_duration_days": 14,
                "allow_google_maps": True,
                "allow_linkedin": False,
                "allow_facebook": False,
                "lead_generation_limit": 500,
                "email_sending_limit": 1000,
                "team_members_limit": 1,
                "campaigns_limit": 3,
                "ai_email_generation": True,
                "ai_response_analysis": False,
                "ai_lead_scoring": False,
                "allow_api_access": False,
                "allow_webhooks": False,
                "allow_custom_integrations": False,
                "priority_support": False,
                "dedicated_account_manager": False,
                "white_label_options": False,
                "is_active": True,
                "is_default": True
            },
            {
                "name": "professional",
                "display_name": "Professional",
                "description": "For growing businesses that need more leads and advanced features",
                "price_monthly": 79.99,
                "price_yearly": 799.99,
                "is_trial": False,
                "trial_duration_days": 14,
                "allow_google_maps": True,
                "allow_linkedin": True,
                "allow_facebook": False,
                "lead_generation_limit": 2000,
                "email_sending_limit": 5000,
                "team_members_limit": 5,
                "campaigns_limit": 10,
                "ai_email_generation": True,
                "ai_response_analysis": True,
                "ai_lead_scoring": True,
                "allow_api_access": False,
                "allow_webhooks": False,
                "allow_custom_integrations": False,
                "priority_support": False,
                "dedicated_account_manager": False,
                "white_label_options": False,
                "is_active": True,
                "is_default": False
            },
            {
                "name": "business",
                "display_name": "Business",
                "description": "For established businesses with high-volume lead generation needs",
                "price_monthly": 199.99,
                "price_yearly": 1999.99,
                "is_trial": False,
                "trial_duration_days": 14,
                "allow_google_maps": True,
                "allow_linkedin": True,
                "allow_facebook": True,
                "lead_generation_limit": 10000,
                "email_sending_limit": 20000,
                "team_members_limit": 20,
                "campaigns_limit": 50,
                "ai_email_generation": True,
                "ai_response_analysis": True,
                "ai_lead_scoring": True,
                "allow_api_access": True,
                "allow_webhooks": True,
                "allow_custom_integrations": False,
                "priority_support": True,
                "dedicated_account_manager": False,
                "white_label_options": False,
                "is_active": True,
                "is_default": False
            },
            {
                "name": "enterprise",
                "display_name": "Enterprise",
                "description": "Custom solutions for large organizations with unlimited needs",
                "price_monthly": 499.99,
                "price_yearly": 4999.99,
                "is_trial": False,
                "trial_duration_days": 30,
                "allow_google_maps": True,
                "allow_linkedin": True,
                "allow_facebook": True,
                "lead_generation_limit": 100000,
                "email_sending_limit": 100000,
                "team_members_limit": 100,
                "campaigns_limit": 200,
                "ai_email_generation": True,
                "ai_response_analysis": True,
                "ai_lead_scoring": True,
                "allow_api_access": True,
                "allow_webhooks": True,
                "allow_custom_integrations": True,
                "priority_support": True,
                "dedicated_account_manager": True,
                "white_label_options": True,
                "is_active": True,
                "is_default": False
            }
        ]
        
        # Create packages
        created_count = 0
        for pkg_data in packages:
            package = Package(**pkg_data)
            db.add(package)
            created_count += 1
            print(f"  ✓ Created: {pkg_data['display_name']} (${pkg_data['price_monthly']}/month)")
        
        db.commit()
        
        print(f"\n✅ Successfully created {created_count} packages!")
        print("\nPackages created:")
        print("  1. Starter - $29.99/month (500 leads, 1 user)")
        print("  2. Professional - $79.99/month (2,000 leads, 5 users)")
        print("  3. Business - $199.99/month (10,000 leads, 20 users)")
        print("  4. Enterprise - $499.99/month (100,000 leads, 100 users)")
        
        return created_count
        
    except Exception as e:
        print(f"❌ Error seeding packages: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
        return 0
    finally:
        db.close()


if __name__ == "__main__":
    print("=" * 60)
    print("SEED DEFAULT PACKAGES")
    print("=" * 60)
    result = seed_packages()
    print("=" * 60)
    if result > 0:
        sys.exit(0)
    else:
        sys.exit(1)

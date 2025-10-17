#!/usr/bin/env python3
"""
Update Package Permissions Script
Updates existing packages to enable Google Maps and Facebook scraping
according to new requirements:
- Free Trial: Google Maps enabled
- Basic: Google Maps + Facebook enabled
"""

import sys
import os

# Add the app directory to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy.orm import Session
from app.core.database import SessionLocal, engine
from app.models.package import Package


def update_packages():
    """Update existing packages with new permissions"""
    db = SessionLocal()
    
    try:
        print("🔄 Updating package permissions...")
        print("-" * 50)
        
        # Update Free Trial package
        free_trial = db.query(Package).filter(Package.name == "free_trial").first()
        if free_trial:
            print(f"\n📦 Updating: {free_trial.display_name}")
            print(f"   Before: Google Maps = {free_trial.allow_google_maps}")
            
            free_trial.allow_google_maps = True
            free_trial.description = "14-day free trial with Google Maps scraping"
            
            print(f"   After:  Google Maps = {free_trial.allow_google_maps} ✅")
            print(f"   Lead Limit: {free_trial.lead_generation_limit} (Super Admin can adjust)")
        else:
            print("\n⚠️  Free Trial package not found")
        
        # Update Basic package
        basic = db.query(Package).filter(Package.name == "basic").first()
        if basic:
            print(f"\n📦 Updating: {basic.display_name}")
            print(f"   Before: Google Maps = {basic.allow_google_maps}, Facebook = {basic.allow_facebook}")
            
            basic.allow_google_maps = True
            basic.allow_facebook = True
            basic.description = "Perfect for small businesses with Google Maps & Facebook scraping"
            
            print(f"   After:  Google Maps = {basic.allow_google_maps} ✅, Facebook = {basic.allow_facebook} ✅")
            print(f"   Lead Limit: {basic.lead_generation_limit} (Super Admin can adjust)")
        else:
            print("\n⚠️  Basic package not found")
        
        # Commit changes
        db.commit()
        
        print("\n" + "=" * 50)
        print("✅ Package permissions updated successfully!")
        print("=" * 50)
        
        # Display all packages
        print("\n📋 Current Package Configuration:")
        print("-" * 50)
        
        packages = db.query(Package).order_by(Package.id).all()
        for pkg in packages:
            print(f"\n{pkg.display_name} ({pkg.name}):")
            print(f"  • Google Maps: {'✅' if pkg.allow_google_maps else '❌'}")
            print(f"  • LinkedIn: {'✅' if pkg.allow_linkedin else '❌'}")
            print(f"  • Facebook: {'✅' if pkg.allow_facebook else '❌'}")
            print(f"  • Lead Limit: {pkg.lead_generation_limit}")
            print(f"  • Email Limit: {pkg.email_sending_limit}")
        
        print("\n" + "=" * 50)
        print("💡 Super Admin can adjust lead limits via:")
        print("   PUT /api/v1/packages/{package_id}")
        print("=" * 50)
        
    except Exception as e:
        print(f"\n❌ Error updating packages: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    print("\n" + "=" * 50)
    print("🚀 PACKAGE PERMISSION UPDATE SCRIPT")
    print("=" * 50)
    
    try:
        update_packages()
        print("\n✅ Script completed successfully!\n")
    except Exception as e:
        print(f"\n❌ Script failed: {e}\n")
        sys.exit(1)

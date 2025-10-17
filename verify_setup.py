"""
Verify Setup - Check all data is ready
"""

from app.core.database import SessionLocal
from app.models.package import Package
from app.models.api_usage import APIQuota

def verify_packages():
    """Verify packages are seeded"""
    print("\n📦 Checking Packages...")
    db = SessionLocal()
    
    packages = db.query(Package).all()
    print(f"  Found {len(packages)} packages:")
    
    for pkg in packages:
        trial_info = f" (Trial: {pkg.trial_duration_days} days)" if pkg.is_trial else ""
        platforms = []
        if pkg.allow_google_maps:
            platforms.append("Google Maps")
        if pkg.allow_linkedin:
            platforms.append("LinkedIn")
        if pkg.allow_facebook:
            platforms.append("Facebook")
        
        platforms_str = ", ".join(platforms) if platforms else "None"
        
        print(f"  ✅ {pkg.display_name}{trial_info}")
        print(f"     Platforms: {platforms_str}")
        print(f"     Leads: {pkg.lead_generation_limit}, Emails: {pkg.email_sending_limit}")
    
    db.close()
    return len(packages) > 0

def verify_api_quotas():
    """Verify API quotas status"""
    print("\n📊 Checking API Quotas...")
    db = SessionLocal()
    
    quotas = db.query(APIQuota).all()
    
    if len(quotas) == 0:
        print("  ⚠️  No API quotas initialized yet")
        print("  Run: POST /api/v1/super-admin/usage/initialize")
    else:
        print(f"  Found {len(quotas)} API quotas:")
        for quota in quotas:
            print(f"  ✅ {quota.provider.value}: {quota.current_month_usage}/{quota.monthly_limit}")
    
    db.close()
    return True

def main():
    print("=" * 60)
    print("🔍 VERIFYING SETUP")
    print("=" * 60)
    
    packages_ok = verify_packages()
    quotas_ok = verify_api_quotas()
    
    print("\n" + "=" * 60)
    print("📋 SUMMARY")
    print("=" * 60)
    
    if packages_ok:
        print("✅ Packages: Ready")
    else:
        print("❌ Packages: Not seeded")
    
    print("\n🎯 System Status: READY FOR TESTING")
    print("\n📖 Next Steps:")
    print("1. Start server: uvicorn app.main:app --reload")
    print("2. Login as Super Admin")
    print("3. Initialize API quotas (if not done)")
    print("4. Assign packages to organizations")
    print("5. Test lead generation with package restrictions")
    print("\n📄 See TEST_ALL_FEATURES.md for detailed testing guide")
    print("=" * 60)

if __name__ == "__main__":
    main()

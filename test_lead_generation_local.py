#!/usr/bin/env python3
"""
Test Lead Generation Locally
Verify that lead scraping works before deploying
"""

import sys
import os
import asyncio
from datetime import datetime

# Add app to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("=" * 80)
print("  TESTING LEAD GENERATION LOCALLY")
print("=" * 80)

# ============================================================================
# TEST 1: Check if user has quota and package
# ============================================================================
print("\n[TEST 1] CHECK USER QUOTA AND PACKAGE")
print("-" * 80)

try:
    from app.core.database import SessionLocal
    from app.models.user import User
    from app.models.organization import Organization
    from app.models.package import Package
    
    db = SessionLocal()
    
    # Find a user with approved package (use your email)
    user = db.query(User).filter(User.email == "asiphe.pamana@sics.co.za").first()
    
    if not user:
        print("❌ User not found! Create user first.")
        sys.exit(1)
    
    print(f"✅ Found user: {user.email}")
    
    # Check organization
    if not user.user_organizations or len(user.user_organizations) == 0:
        print("❌ User has no organization!")
        sys.exit(1)
    
    org = user.user_organizations[0].organization
    print(f"✅ Organization: {org.name}")
    
    # Check package
    if not org.package_id:
        print("❌ Organization has no package assigned!")
        print("   Run fix_quotas.py first!")
        sys.exit(1)
    
    package = db.query(Package).filter(Package.id == org.package_id).first()
    print(f"✅ Package: {package.display_name}")
    
    # Check quotas
    print(f"\nQuotas:")
    print(f"  Lead Generation Limit: {org.lead_generation_limit}")
    print(f"  Email Sending Limit: {org.email_sending_limit}")
    print(f"  Google Maps Enabled: {package.allow_google_maps}")
    
    if org.lead_generation_limit == 0:
        print("\n❌ Lead generation limit is 0!")
        print("   Run fix_quotas.py first!")
        sys.exit(1)
    
    if not package.allow_google_maps:
        print("\n❌ Google Maps scraping not enabled in package!")
        sys.exit(1)
    
    print("\n✅ User has quota and package access!")
    
    db.close()
    
except Exception as e:
    print(f"❌ ERROR: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# ============================================================================
# TEST 2: Check if QuotaService allows access
# ============================================================================
print("\n[TEST 2] CHECK QUOTA SERVICE")
print("-" * 80)

try:
    from app.core.database import SessionLocal
    from app.models.user import User
    from app.services.quota_service import QuotaService
    
    db = SessionLocal()
    user = db.query(User).filter(User.email == "asiphe.pamana@sics.co.za").first()
    
    quota_service = QuotaService(db)
    
    # Check feature access
    has_google_maps = quota_service.check_feature_access(user, "google_maps")
    print(f"Google Maps Access: {has_google_maps}")
    
    if not has_google_maps:
        print("❌ QuotaService denies Google Maps access!")
        print("   Check package assignment!")
        sys.exit(1)
    
    print("✅ QuotaService grants access!")
    
    db.close()
    
except Exception as e:
    print(f"❌ ERROR: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# ============================================================================
# TEST 3: Test Google Places API (if available)
# ============================================================================
print("\n[TEST 3] TEST GOOGLE PLACES API")
print("-" * 80)

try:
    import os
    from googlemaps import Client as GoogleMapsClient
    
    api_key = os.getenv('GOOGLE_MAPS_API_KEY')
    
    if not api_key:
        print("⚠️  GOOGLE_MAPS_API_KEY not set in environment")
        print("   Skipping Google Places API test")
        print("   Lead generation will use fallback method")
    else:
        print(f"✅ Google Maps API Key found: {api_key[:10]}...")
        
        try:
            gmaps = GoogleMapsClient(key=api_key)
            
            # Test search
            print("\nTesting search: 'plumbers in London'")
            results = gmaps.places(query="plumbers in London")
            
            if results and 'results' in results:
                print(f"✅ API working! Found {len(results['results'])} results")
                
                if len(results['results']) > 0:
                    sample = results['results'][0]
                    print(f"\nSample result:")
                    print(f"  Name: {sample.get('name', 'N/A')}")
                    print(f"  Address: {sample.get('formatted_address', 'N/A')}")
                    print(f"  Rating: {sample.get('rating', 'N/A')}")
            else:
                print("⚠️  API returned no results")
        
        except Exception as e:
            print(f"❌ Google Maps API error: {e}")
            print("   Check API key validity and billing")
    
except ImportError:
    print("⚠️  googlemaps package not installed")
    print("   Install: pip install googlemaps")
except Exception as e:
    print(f"❌ ERROR: {e}")

# ============================================================================
# TEST 4: Test Celery Worker (if available)
# ============================================================================
print("\n[TEST 4] CHECK CELERY WORKER")
print("-" * 80)

try:
    from celery import Celery
    from app.core.config import settings
    
    # Check if Redis is configured
    if hasattr(settings, 'CELERY_BROKER_URL'):
        print(f"✅ Celery broker configured: {settings.CELERY_BROKER_URL[:20]}...")
        
        # Try to ping Celery
        try:
            from app.workers.celery_app import celery_app
            
            # Check if worker is running
            inspect = celery_app.control.inspect()
            active = inspect.active()
            
            if active:
                print(f"✅ Celery worker is running!")
                print(f"   Workers: {list(active.keys())}")
            else:
                print("⚠️  Celery worker not running")
                print("   Start with: celery -A app.workers.celery_app worker --loglevel=info")
        except Exception as e:
            print(f"⚠️  Cannot connect to Celery: {e}")
            print("   Make sure Redis is running and worker is started")
    else:
        print("⚠️  Celery not configured")
        print("   Lead generation will run synchronously")
    
except ImportError:
    print("⚠️  Celery not installed")
    print("   Install: pip install celery redis")
except Exception as e:
    print(f"⚠️  Celery check failed: {e}")

# ============================================================================
# TEST 5: Simulate Lead Generation Request
# ============================================================================
print("\n[TEST 5] SIMULATE LEAD GENERATION REQUEST")
print("-" * 80)

try:
    from app.core.database import SessionLocal
    from app.models.user import User
    from app.models.lead import Lead
    from app.services.quota_service import QuotaService
    from datetime import datetime
    from sqlalchemy import func
    
    db = SessionLocal()
    user = db.query(User).filter(User.email == "asiphe.pamana@sics.co.za").first()
    org = user.user_organizations[0].organization
    
    # Check current usage
    now = datetime.utcnow()
    start_of_month = datetime(now.year, now.month, 1)
    leads_this_month = db.query(func.count(Lead.id)).filter(
        Lead.organization_id == org.id,
        Lead.created_at >= start_of_month
    ).scalar() or 0
    
    print(f"Current usage: {leads_this_month}/{org.lead_generation_limit}")
    
    remaining = org.lead_generation_limit - leads_this_month
    print(f"Remaining quota: {remaining}")
    
    if remaining <= 0:
        print("❌ No quota remaining!")
        sys.exit(1)
    
    print("✅ Quota available for lead generation!")
    
    # Simulate creating a test lead
    print("\nSimulating lead creation...")
    test_lead = Lead(
        organization_id=org.id,
        first_name="Test",
        last_name="Plumber",
        company="Test Plumbing Ltd",
        email="test@plumbing.com",
        phone="+44 20 1234 5678",
        website="https://testplumbing.com",
        job_title="Owner",
        created_by_user_id=user.id
    )
    
    db.add(test_lead)
    db.commit()
    
    print(f"✅ Test lead created! ID: {test_lead.id}")
    
    # Clean up test lead
    db.delete(test_lead)
    db.commit()
    print("✅ Test lead cleaned up")
    
    db.close()
    
except Exception as e:
    print(f"❌ ERROR: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# ============================================================================
# TEST 6: Test Endpoint (if server is running)
# ============================================================================
print("\n[TEST 6] TEST API ENDPOINT (Optional)")
print("-" * 80)

try:
    import requests
    
    # Check if local server is running
    try:
        response = requests.get("http://localhost:8000/health", timeout=2)
        if response.status_code == 200:
            print("✅ Local server is running!")
            
            # Try to get token (you'll need to login first)
            print("\nTo test the full endpoint:")
            print("1. Start server: uvicorn app.main:app --reload")
            print("2. Login and get token")
            print("3. Test endpoint:")
            print("   curl -X POST http://localhost:8000/api/v1/scraping/google-places \\")
            print("     -H 'Authorization: Bearer <token>' \\")
            print("     -H 'Content-Type: application/json' \\")
            print("     -d '{\"business_type\": \"plumbers\", \"location\": \"London\", \"max_results\": 2}'")
        else:
            print("⚠️  Server responded with status:", response.status_code)
    except requests.exceptions.ConnectionError:
        print("⚠️  Local server not running")
        print("   Start with: uvicorn app.main:app --reload")
    
except ImportError:
    print("⚠️  requests package not installed")
    print("   Install: pip install requests")

# ============================================================================
# SUMMARY
# ============================================================================
print("\n" + "=" * 80)
print("  TEST SUMMARY")
print("=" * 80)

print("\n✅ CORE TESTS PASSED!")
print("\nWhat works:")
print("  1. ✅ User has organization and package")
print("  2. ✅ Quota is assigned (> 0)")
print("  3. ✅ QuotaService grants access")
print("  4. ✅ Database can store leads")

print("\nWhat to check manually:")
print("  - Google Maps API key (if using real scraping)")
print("  - Celery worker (if using async tasks)")
print("  - Local server (if testing full endpoint)")

print("\n" + "=" * 80)
print("  READY FOR DEPLOYMENT")
print("=" * 80)

print("\nNext steps:")
print("1. Commit and push code:")
print("   git add app/api/v1/super_admin.py app/api/v1/api.py app/main.py app/fix_quotas.py")
print("   git commit -m 'Fix: Super admin packages endpoint and quota system'")
print("   git push origin main")
print("")
print("2. On Render Shell, run:")
print("   python app/fix_quotas.py")
print("")
print("3. Fix frontend VITE_API_URL (remove /api/v1)")
print("")
print("4. Test lead generation on production")

print("\n" + "=" * 80)

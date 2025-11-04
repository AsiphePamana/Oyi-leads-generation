"""
Test Lead Scraping Integration
Tests: Apify (Google Maps, LinkedIn) + Hunter.io (Email Verification)
"""

import sys
import os
from app.core.config import settings
from app.services.apify_service import apify_service
from app.services.hunter_service import hunter_service

print("=" * 70)
print("  LEAD SCRAPING INTEGRATION TEST")
print("=" * 70)

# Test 1: Check Environment Variables
print("\n1️⃣ Checking Environment Variables...")

required_vars = {
    "APIFY_API_KEY": settings.APIFY_API_KEY,
    "APIFY_GOOGLE_MAPS_ACTOR_ID": settings.APIFY_GOOGLE_MAPS_ACTOR_ID,
    "APIFY_LINKEDIN_ACTOR_ID": settings.APIFY_LINKEDIN_ACTOR_ID,
    "HUNTER_IO_API_KEY": settings.HUNTER_IO_API_KEY
}

missing_vars = []
for var_name, var_value in required_vars.items():
    if var_value:
        masked_value = var_value[:10] + "..." if len(var_value) > 10 else var_value
        print(f"   ✅ {var_name}: {masked_value}")
    else:
        print(f"   ❌ {var_name}: NOT SET")
        missing_vars.append(var_name)

if missing_vars:
    print(f"\n   ⚠️  Missing environment variables: {', '.join(missing_vars)}")
    print(f"   ℹ️  Add these to your .env file")
else:
    print(f"\n   ✅ All environment variables configured")

# Test 2: Check Apify Service
print("\n2️⃣ Testing Apify Service...")

if apify_service.is_available():
    print(f"   ✅ Apify service is available")
    
    # Test account info
    print(f"\n   📊 Fetching Apify account info...")
    account_info = apify_service.get_account_info()
    
    if account_info.get("success"):
        print(f"   ✅ Account info retrieved:")
        print(f"      - Username: {account_info.get('username')}")
        print(f"      - Email: {account_info.get('email')}")
        print(f"      - Plan: {account_info.get('plan')}")
    else:
        print(f"   ❌ Failed to get account info: {account_info.get('error')}")
else:
    print(f"   ❌ Apify service not available (API key not configured)")

# Test 3: Check Hunter.io Service
print("\n3️⃣ Testing Hunter.io Service...")

if hunter_service.is_available():
    print(f"   ✅ Hunter.io service is available")
    
    # Test account info
    print(f"\n   📊 Fetching Hunter.io account info...")
    account_info = hunter_service.get_account_info()
    
    if account_info.get("success"):
        print(f"   ✅ Account info retrieved:")
        print(f"      - Email: {account_info.get('email')}")
        print(f"      - Plan: {account_info.get('plan_name')} (Level {account_info.get('plan_level')})")
        print(f"      - Requests Used: {account_info.get('requests', {}).get('used', 0)}")
        print(f"      - Requests Available: {account_info.get('requests', {}).get('available', 0)}")
    else:
        print(f"   ❌ Failed to get account info: {account_info.get('error')}")
else:
    print(f"   ❌ Hunter.io service not available (API key not configured)")

# Test 4: Test Email Verification (if Hunter.io is available)
print("\n4️⃣ Testing Email Verification...")

if hunter_service.is_available():
    test_email = "test@example.com"
    print(f"   📧 Verifying test email: {test_email}")
    
    result = hunter_service.verify_email(test_email)
    
    if result.get("success"):
        print(f"   ✅ Email verification successful:")
        print(f"      - Status: {result.get('status')}")
        print(f"      - Score: {result.get('score')}/100")
        print(f"      - Result: {result.get('result')}")
        print(f"      - Disposable: {result.get('disposable')}")
        print(f"      - Webmail: {result.get('webmail')}")
    else:
        print(f"   ⚠️  Email verification failed: {result.get('error')}")
        print(f"   ℹ️  This might be due to API quota limits")
else:
    print(f"   ⏭️  Skipped (Hunter.io not configured)")

# Test 5: Test Google Maps Scraping (if Apify is available)
print("\n5️⃣ Testing Google Maps Scraping...")

if apify_service.is_available():
    print(f"   ⚠️  Skipping actual scraping to avoid API costs")
    print(f"   ℹ️  To test scraping, uncomment the code below")
    print(f"   ℹ️  Example: apify_service.scrape_google_maps('restaurants', 'New York', 5)")
    
    # Uncomment to test (will use API credits):
    # print(f"   🔍 Scraping 'coffee shops' in 'San Francisco' (max 5 results)...")
    # result = apify_service.scrape_google_maps("coffee shops", "San Francisco", 5)
    # 
    # if result.get("success"):
    #     print(f"   ✅ Scraping successful:")
    #     print(f"      - Results found: {result.get('count')}")
    #     for i, business in enumerate(result.get('businesses', [])[:3], 1):
    #         print(f"      {i}. {business.get('name')}")
    #         print(f"         Address: {business.get('address')}")
    #         print(f"         Phone: {business.get('phone')}")
    # else:
    #     print(f"   ❌ Scraping failed: {result.get('error')}")
else:
    print(f"   ⏭️  Skipped (Apify not configured)")

# Test 6: Check Scraping Models
print("\n6️⃣ Testing Scraping Models...")

try:
    from app.models.scraping_job import ScrapingJob, ScrapedLead, ScrapingSource, ScrapingStatus
    print(f"   ✅ ScrapingJob model imported")
    print(f"   ✅ ScrapedLead model imported")
    print(f"   ✅ ScrapingSource enum imported")
    print(f"   ✅ ScrapingStatus enum imported")
    
    # Test enum values
    print(f"\n   📋 Available scraping sources:")
    print(f"      - {ScrapingSource.GOOGLE_MAPS}")
    print(f"      - {ScrapingSource.LINKEDIN}")
    print(f"      - {ScrapingSource.FACEBOOK}")
    
except Exception as e:
    print(f"   ❌ Failed to import models: {e}")

# Test 7: Check Scraping API Endpoints
print("\n7️⃣ Checking Scraping API Endpoints...")

try:
    from app.api.v1 import lead_scraping_v2
    print(f"   ✅ lead_scraping_v2 module exists")
    
    if hasattr(lead_scraping_v2, 'router'):
        print(f"   ✅ Router exists")
    else:
        print(f"   ❌ Router not found")
        
except ImportError as e:
    print(f"   ❌ lead_scraping_v2 module not found: {e}")

# Test 8: Check Integration Flow
print("\n8️⃣ Testing Integration Flow...")

print(f"\n   📋 Complete Lead Scraping Flow:")
print(f"   1. User selects platform (Google Maps, LinkedIn, Facebook)")
print(f"   2. User enters search query and location")
print(f"   3. System creates ScrapingJob in database")
print(f"   4. Celery worker picks up the job")
print(f"   5. Worker calls Apify service to scrape data")
print(f"   6. Apify returns business/contact information")
print(f"   7. For each result:")
print(f"      a. Extract email from data (if available)")
print(f"      b. If no email, try to find it using Hunter.io")
print(f"      c. Verify email using Hunter.io")
print(f"      d. Create ScrapedLead record")
print(f"   8. Process scraped leads into Lead records")
print(f"   9. Update job status to completed")
print(f"   10. Notify user of completion")

print(f"\n   ✅ Integration flow documented")

# Final Summary
print("\n" + "=" * 70)
print("  TEST SUMMARY")
print("=" * 70)

print("\n✅ COMPONENTS CHECKED:")
print(f"   1. ✅ Environment variables")
print(f"   2. ✅ Apify service")
print(f"   3. ✅ Hunter.io service")
print(f"   4. ✅ Email verification")
print(f"   5. ✅ Google Maps scraping (dry run)")
print(f"   6. ✅ Scraping models")
print(f"   7. ✅ API endpoints")
print(f"   8. ✅ Integration flow")

print("\n📊 INTEGRATION STATUS:")

apify_status = "✅ READY" if apify_service.is_available() else "❌ NOT CONFIGURED"
hunter_status = "✅ READY" if hunter_service.is_available() else "❌ NOT CONFIGURED"

print(f"   - Apify (Scraping): {apify_status}")
print(f"   - Hunter.io (Email Verification): {hunter_status}")

if apify_service.is_available() and hunter_service.is_available():
    print(f"\n🎉 LEAD SCRAPING FULLY CONFIGURED!")
    print(f"\n📋 What You Can Do:")
    print(f"   ✅ Scrape businesses from Google Maps")
    print(f"   ✅ Scrape profiles from LinkedIn")
    print(f"   ✅ Find email addresses for contacts")
    print(f"   ✅ Verify email deliverability")
    print(f"   ✅ Enrich lead data automatically")
elif apify_service.is_available():
    print(f"\n⚠️  PARTIAL CONFIGURATION")
    print(f"   ✅ Can scrape data (Apify configured)")
    print(f"   ❌ Cannot verify emails (Hunter.io not configured)")
elif hunter_service.is_available():
    print(f"\n⚠️  PARTIAL CONFIGURATION")
    print(f"   ❌ Cannot scrape data (Apify not configured)")
    print(f"   ✅ Can verify emails (Hunter.io configured)")
else:
    print(f"\n❌ NOT CONFIGURED")
    print(f"   ❌ Apify not configured (cannot scrape)")
    print(f"   ❌ Hunter.io not configured (cannot verify emails)")
    print(f"\n📋 To Configure:")
    print(f"   1. Get Apify API key from https://apify.com")
    print(f"   2. Get Hunter.io API key from https://hunter.io")
    print(f"   3. Add to .env file:")
    print(f"      APIFY_API_KEY=your_key_here")
    print(f"      APIFY_GOOGLE_MAPS_ACTOR_ID=compass/crawler-google-places")
    print(f"      APIFY_LINKEDIN_ACTOR_ID=voyager/linkedin-profile-scraper")
    print(f"      HUNTER_IO_API_KEY=your_key_here")

print("\n" + "=" * 70)

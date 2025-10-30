#!/usr/bin/env python3
"""
Lead Generation Diagnostic Tool
Checks all components: Apify, Hunter.io, Package Access, API Keys
"""

import sys
sys.path.insert(0, '.')

import requests
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from app.core.config import settings
from app.models.user import User
from app.models.organization import Organization
from app.models.package import Package
from app.services.apify_service import apify_service
from app.services.hunter_service import hunter_service

print("=" * 80)
print("🔍 LEAD GENERATION DIAGNOSTIC TOOL")
print("=" * 80)
print("")

# ============================================================================
# 1. CHECK API KEYS
# ============================================================================
print("📋 STEP 1: API KEY CONFIGURATION")
print("-" * 80)

# Apify
apify_key = settings.APIFY_API_KEY
if apify_key:
    masked = apify_key[:15] + "..." + apify_key[-4:]
    print(f"✅ Apify API Key: {masked}")
else:
    print("❌ Apify API Key: NOT CONFIGURED")

# Hunter.io
hunter_key = settings.HUNTER_IO_API_KEY
if hunter_key:
    masked = hunter_key[:10] + "..." + hunter_key[-4:]
    print(f"✅ Hunter.io API Key: {masked}")
else:
    print("❌ Hunter.io API Key: NOT CONFIGURED")

# Actor IDs
print(f"✅ Google Maps Actor: {settings.APIFY_GOOGLE_MAPS_ACTOR_ID}")
print(f"✅ LinkedIn Actor: {settings.APIFY_LINKEDIN_ACTOR_ID or 'Not configured'}")
print(f"✅ Facebook Actor: {settings.APIFY_FACEBOOK_ACTOR_ID or 'Not configured'}")
print("")

# ============================================================================
# 2. TEST APIFY CONNECTION
# ============================================================================
print("📋 STEP 2: APIFY API CONNECTION TEST")
print("-" * 80)

if apify_key:
    try:
        response = requests.get(
            "https://api.apify.com/v2/users/me",
            params={"token": apify_key},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json().get("data", {})
            print(f"✅ Apify Connection: SUCCESS")
            print(f"   Username: {data.get('username')}")
            print(f"   Email: {data.get('email')}")
            print(f"   Plan: {data.get('plan', {}).get('name', 'Unknown')}")
            
            # Check credits
            usage_data = data.get('usageStats', {})
            print(f"   Monthly compute units: {usage_data.get('computeUnits', {}).get('current', 0)}")
        elif response.status_code == 401:
            print(f"❌ Apify Connection: AUTHENTICATION FAILED")
            print(f"   Error: Invalid or expired API key")
        else:
            print(f"❌ Apify Connection: FAILED (Status: {response.status_code})")
            print(f"   Response: {response.text[:200]}")
    except Exception as e:
        print(f"❌ Apify Connection: ERROR")
        print(f"   {str(e)}")
else:
    print("❌ Skipped - API key not configured")

print("")

# ============================================================================
# 3. TEST HUNTER.IO CONNECTION
# ============================================================================
print("📋 STEP 3: HUNTER.IO API CONNECTION TEST")
print("-" * 80)

if hunter_key:
    try:
        response = requests.get(
            "https://api.hunter.io/v2/account",
            params={"api_key": hunter_key},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json().get("data", {})
            print(f"✅ Hunter.io Connection: SUCCESS")
            print(f"   Email: {data.get('email')}")
            print(f"   Plan: {data.get('plan_name', 'Unknown')}")
            print(f"   Requests used: {data.get('requests', {}).get('used', 0)}/{data.get('requests', {}).get('available', 0)}")
            print(f"   Email verification credits: {data.get('requests', {}).get('used', 0)}")
        elif response.status_code == 401:
            print(f"❌ Hunter.io Connection: AUTHENTICATION FAILED")
            print(f"   Error: Invalid API key")
        else:
            print(f"❌ Hunter.io Connection: FAILED (Status: {response.status_code})")
            print(f"   Response: {response.text[:200]}")
    except Exception as e:
        print(f"❌ Hunter.io Connection: ERROR")
        print(f"   {str(e)}")
else:
    print("❌ Skipped - API key not configured")

print("")

# ============================================================================
# 4. CHECK USER PACKAGE & PERMISSIONS
# ============================================================================
print("📋 STEP 4: USER PACKAGE & PLATFORM ACCESS")
print("-" * 80)

engine = create_engine(str(settings.DATABASE_URL))
with Session(engine) as db:
    # Get test user
    test_user = db.query(User).filter(User.email == "vukile@sics.co.za").first()
    
    if not test_user:
        print("❌ Test user not found: vukile@sics.co.za")
    else:
        print(f"✅ User: {test_user.email}")
        print(f"   ID: {test_user.id}")
        print(f"   Role: {test_user.role}")
        print("")
        
        # Check organization
        if not test_user.user_organizations:
            print("❌ NO ORGANIZATION ASSIGNED")
            print("   User must be assigned to an organization")
        else:
            org = test_user.user_organizations[0].organization
            print(f"✅ Organization: {org.name}")
            print(f"   ID: {org.id}")
            print(f"   Lead Generation Limit: {org.lead_generation_limit or 10000}")
            print("")
            
            # Check package
            if not org.package_id:
                print("❌ NO PACKAGE ASSIGNED")
                print("   Organization needs a package to use lead generation")
            else:
                package = db.query(Package).filter(Package.id == org.package_id).first()
                
                if not package:
                    print(f"❌ INVALID PACKAGE ID: {org.package_id}")
                else:
                    print(f"✅ Package: {package.display_name}")
                    print(f"   ID: {package.id}")
                    print(f"   Price: ${package.price_monthly}/month")
                    print("")
                    print("   Platform Access:")
                    print(f"   {'✅' if package.allow_google_maps else '❌'} Google Maps: {'Enabled' if package.allow_google_maps else 'DISABLED'}")
                    print(f"   {'✅' if package.allow_linkedin else '❌'} LinkedIn: {'Enabled' if package.allow_linkedin else 'DISABLED'}")
                    print(f"   {'✅' if package.allow_facebook else '❌'} Facebook: {'Enabled' if package.allow_facebook else 'DISABLED'}")
                    print("")
                    
                    # Check if any platforms are disabled
                    if not package.allow_google_maps and not package.allow_linkedin and not package.allow_facebook:
                        print("⚠️  WARNING: ALL PLATFORMS ARE DISABLED")
                        print("   User cannot generate leads with current package")
                    elif not package.allow_google_maps:
                        print("⚠️  Google Maps is disabled - user needs package upgrade")
                    
                    if not package.allow_linkedin:
                        print("⚠️  LinkedIn is disabled - user needs package upgrade")
                    
                    if not package.allow_facebook:
                        print("⚠️  Facebook is disabled - user needs package upgrade")

print("")

# ============================================================================
# 5. TEST GOOGLE MAPS SCRAPING
# ============================================================================
print("📋 STEP 5: TEST GOOGLE MAPS SCRAPING")
print("-" * 80)

if apify_key and settings.APIFY_GOOGLE_MAPS_ACTOR_ID:
    print("Testing Google Maps scraper with test query...")
    print("Query: 'plumber', Location: 'East London, South Africa', Max: 2")
    print("")
    
    try:
        result = apify_service.scrape_google_maps(
            search_query="plumber",
            location="East London, South Africa",
            max_results=2
        )
        
        if result.get("success"):
            print(f"✅ Google Maps Scraping: SUCCESS")
            print(f"   Businesses found: {result.get('count', 0)}")
            
            if result.get("businesses"):
                for i, biz in enumerate(result.get("businesses", [])[:2], 1):
                    print(f"\n   Business {i}:")
                    print(f"     Name: {biz.get('name')}")
                    print(f"     Address: {biz.get('address')}")
                    print(f"     Phone: {biz.get('phone') or 'N/A'}")
                    print(f"     Rating: {biz.get('rating') or 'N/A'}")
        else:
            print(f"❌ Google Maps Scraping: FAILED")
            print(f"   Error: {result.get('error')}")
            if result.get('details'):
                print(f"   Details: {result.get('details')}")
    
    except Exception as e:
        print(f"❌ Google Maps Scraping: ERROR")
        print(f"   {str(e)}")
else:
    print("❌ Skipped - Apify not configured")

print("")

# ============================================================================
# 6. SUMMARY & RECOMMENDATIONS
# ============================================================================
print("=" * 80)
print("📊 DIAGNOSTIC SUMMARY")
print("=" * 80)
print("")

issues_found = []
recommendations = []

# Check API keys
if not apify_key:
    issues_found.append("Apify API key not configured")
    recommendations.append("Add APIFY_API_KEY to .env file")

if not hunter_key:
    issues_found.append("Hunter.io API key not configured")
    recommendations.append("Add HUNTER_IO_API_KEY to .env file")

# Check package
engine = create_engine(str(settings.DATABASE_URL))
with Session(engine) as db:
    test_user = db.query(User).filter(User.email == "vukile@sics.co.za").first()
    
    if test_user and test_user.user_organizations:
        org = test_user.user_organizations[0].organization
        
        if not org.package_id:
            issues_found.append("No package assigned to organization")
            recommendations.append("Assign a package to the organization via super admin dashboard")
        else:
            package = db.query(Package).filter(Package.id == org.package_id).first()
            
            if package:
                if not package.allow_google_maps and not package.allow_linkedin and not package.allow_facebook:
                    issues_found.append("All lead generation platforms are disabled in current package")
                    recommendations.append("Enable at least one platform in the package settings or upgrade package")

if issues_found:
    print("⚠️  ISSUES FOUND:")
    for i, issue in enumerate(issues_found, 1):
        print(f"   {i}. {issue}")
    print("")
    
    print("💡 RECOMMENDATIONS:")
    for i, rec in enumerate(recommendations, 1):
        print(f"   {i}. {rec}")
else:
    print("✅ NO CRITICAL ISSUES FOUND")
    print("   System is configured correctly")

print("")
print("=" * 80)
print("🎯 NEXT STEPS:")
print("   1. Fix any issues listed above")
print("   2. Restart backend if configuration changed")
print("   3. Test lead generation from frontend")
print("=" * 80)

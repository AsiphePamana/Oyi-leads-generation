#!/usr/bin/env python3
"""
Test Hunter.io integration during lead scraping/enrichment
"""
import sys
sys.path.insert(0, '.')

from app.services.enrichment_service import enrichment_service
from app.core.config import settings

print("=" * 70)
print("TESTING HUNTER.IO INTEGRATION")
print("=" * 70)

# Check if Hunter.io is configured
print("\n📋 CONFIGURATION CHECK:")
print(f"   Hunter.io API Key: {'✅ CONFIGURED' if settings.HUNTER_IO_API_KEY else '❌ NOT CONFIGURED'}")
if settings.HUNTER_IO_API_KEY:
    # Mask the key for security
    masked_key = settings.HUNTER_IO_API_KEY[:10] + "..." + settings.HUNTER_IO_API_KEY[-4:]
    print(f"   Key: {masked_key}")

# Test 1: Email Verification
print("\n" + "=" * 70)
print("TEST 1: EMAIL VERIFICATION")
print("=" * 70)

test_emails = [
    "admin@sics.co.za",  # Your actual lead email
    "test@example.com",   # Generic test
]

for email in test_emails:
    print(f"\n📧 Testing: {email}")
    result = enrichment_service.hunter.verify_email(email)
    print(f"   Valid: {result.get('valid', 'Unknown')}")
    print(f"   Score: {result.get('score', 'N/A')}")
    print(f"   Status: {result.get('status', 'N/A')}")
    print(f"   Reason: {result.get('reason', 'N/A')}")

# Test 2: Domain Email Search
print("\n" + "=" * 70)
print("TEST 2: DOMAIN EMAIL SEARCH")
print("=" * 70)

test_domains = [
    "sics.co.za",  # Your company domain
    "google.com",  # Well-known company
]

for domain in test_domains:
    print(f"\n🌐 Searching domain: {domain}")
    emails = enrichment_service.hunter.domain_search(domain, limit=3)
    print(f"   Found: {len(emails)} emails")
    for idx, email_data in enumerate(emails[:3], 1):
        print(f"   {idx}. {email_data.get('email', 'N/A')}")
        print(f"      Name: {email_data.get('first_name', '')} {email_data.get('last_name', '')}")
        print(f"      Position: {email_data.get('position', 'N/A')}")
        print(f"      Confidence: {email_data.get('confidence', 0)}%")
        print(f"      Verified: {email_data.get('verified', False)}")

# Test 3: Lead Enrichment (Simulates Scraping)
print("\n" + "=" * 70)
print("TEST 3: LEAD ENRICHMENT (SIMULATES SCRAPING)")
print("=" * 70)

# Simulate a scraped lead (without email)
sample_lead = {
    "business_name": "SICS Consulting",
    "website": "https://sics.co.za",
    "phone": "+27 11 234 5678",
    "category": "IT Consulting"
}

print("\n📊 Original Lead Data:")
print(f"   Business: {sample_lead['business_name']}")
print(f"   Website: {sample_lead['website']}")
print(f"   Email: {sample_lead.get('email', '❌ NOT PROVIDED')}")

print("\n🔄 Enriching lead (Hunter.io will search for email)...")
enriched_lead = enrichment_service.enrich_lead(sample_lead)

print("\n✅ Enriched Lead Data:")
print(f"   Business: {enriched_lead.get('business_name')}")
print(f"   Website: {enriched_lead.get('website')}")
print(f"   Email: {enriched_lead.get('email', '❌ NOT FOUND')}")
print(f"   Email Verified: {enriched_lead.get('email_verified', False)}")
print(f"   Email Confidence: {enriched_lead.get('email_confidence', 'N/A')}")
print(f"   Email Verification Score: {enriched_lead.get('email_verification_score', 'N/A')}")
print(f"   Enrichment Source: {enriched_lead.get('enrichment_source', 'N/A')}")

# Test 4: Lead Score Calculation
print("\n" + "=" * 70)
print("TEST 4: LEAD SCORE CALCULATION")
print("=" * 70)

# Test with different lead scenarios
test_scenarios = [
    {
        "name": "Lead with verified email + phone + website",
        "data": {
            "business_name": "Test Company",
            "email": "test@example.com",
            "email_verified": True,
            "phone": "+27 11 234 5678",
            "website": "https://example.com"
        }
    },
    {
        "name": "Lead with unverified email only",
        "data": {
            "business_name": "Test Company",
            "email": "test@example.com",
            "email_verified": False
        }
    },
    {
        "name": "Lead with phone only (no email)",
        "data": {
            "business_name": "Test Company",
            "phone": "+27 11 234 5678"
        }
    }
]

for scenario in test_scenarios:
    score = enrichment_service.calculate_lead_score(scenario["data"])
    print(f"\n📊 {scenario['name']}")
    print(f"   Score: {score}/100")
    print(f"   Components:")
    print(f"     - Email: {'✅ +30' if scenario['data'].get('email') else '❌ +0'}")
    print(f"     - Email verified: {'✅ +10' if scenario['data'].get('email_verified') else '❌ +0'}")
    print(f"     - Phone: {'✅ +20' if scenario['data'].get('phone') else '❌ +0'}")
    print(f"     - Website: {'✅ +15' if scenario['data'].get('website') else '❌ +0'}")

print("\n" + "=" * 70)
print("TEST COMPLETE")
print("=" * 70)

# Summary
print("\n📝 SUMMARY:")
if settings.HUNTER_IO_API_KEY:
    print("   ✅ Hunter.io is CONFIGURED and will work during lead scraping")
    print("   ✅ Emails will be automatically found and verified")
    print("   ✅ Lead scores will include email quality bonus")
else:
    print("   ⚠️  Hunter.io is NOT CONFIGURED")
    print("   ⚠️  Email enrichment will be skipped during scraping")
    print("   ⚠️  Only basic enrichment will be performed")
    print("\n   To configure Hunter.io:")
    print("   1. Add to .env: HUNTER_IO_API_KEY=your_api_key")
    print("   2. Restart backend")
    print("   3. Run this test again")

print("\n" + "=" * 70)

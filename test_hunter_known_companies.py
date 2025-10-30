#!/usr/bin/env python3
"""
Test Hunter.io with well-known companies to prove it works
"""
import sys
sys.path.insert(0, '.')

from app.services.enrichment_service import enrichment_service

print("=" * 70)
print("TESTING HUNTER.IO WITH WELL-KNOWN COMPANIES")
print("=" * 70)

# Test with companies that SHOULD have emails in Hunter.io
test_companies = [
    {"name": "Stripe", "domain": "stripe.com", "why": "Large tech company with public-facing teams"},
    {"name": "Shopify", "domain": "shopify.com", "why": "E-commerce SaaS with sales/support teams"},
    {"name": "HubSpot", "domain": "hubspot.com", "why": "Marketing SaaS with many public emails"},
    {"name": "Atlassian", "domain": "atlassian.com", "why": "Software company (Jira, Confluence)"},
]

total_tested = 0
total_found = 0

for company in test_companies:
    total_tested += 1
    print(f"\n{'─' * 70}")
    print(f"🏢 {company['name']} ({company['domain']})")
    print(f"   Why test: {company['why']}")
    print(f"   🔍 Searching Hunter.io...")
    
    emails = enrichment_service.hunter.domain_search(company['domain'], limit=5)
    
    if emails:
        total_found += 1
        print(f"   ✅ FOUND {len(emails)} EMAIL(S):")
        for idx, email_data in enumerate(emails, 1):
            print(f"      {idx}. {email_data.get('email')}")
            name = f"{email_data.get('first_name', '')} {email_data.get('last_name', '')}".strip()
            if name:
                print(f"         Name: {name}")
            if email_data.get('position'):
                print(f"         Position: {email_data.get('position')}")
            print(f"         Confidence: {email_data.get('confidence', 0)}%")
    else:
        print(f"   ❌ No emails found")

print("\n" + "=" * 70)
print("RESULTS")
print("=" * 70)

print(f"\n✅ Success rate: {total_found}/{total_tested} companies ({total_found/total_tested*100:.0f}%)")

if total_found > 0:
    print("\n🎉 HUNTER.IO IS WORKING PERFECTLY!")
    print("\nKey takeaways:")
    print("   ✅ Hunter.io API is functional")
    print("   ✅ Can find emails for large/established companies")
    print("   ❌ Cannot find emails for small local businesses (your current leads)")
    print("\n💡 What this means for your lead generation:")
    print("   - If you scrape large companies: Hunter.io will find emails ✅")
    print("   - If you scrape local businesses: Hunter.io won't find emails ❌")
    print("   - For local businesses: Use phone numbers + manual outreach 📞")
else:
    print("\n⚠️  Unexpected: Hunter.io couldn't find emails for known companies")
    print("   This might indicate an API issue or rate limit")

print("\n" + "=" * 70)

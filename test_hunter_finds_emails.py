#!/usr/bin/env python3
"""
Test if Hunter.io can find emails for existing leads
"""
import sys
sys.path.insert(0, '.')

from app.core.database import SessionLocal
from app.models.lead import Lead
from app.services.enrichment_service import enrichment_service
import re

db = SessionLocal()

print("=" * 70)
print("TESTING HUNTER.IO EMAIL FINDING FOR EXISTING LEADS")
print("=" * 70)

# Get all leads for organization 17 (your org)
leads = db.query(Lead).filter(Lead.organization_id == 17).all()

print(f"\n📊 Found {len(leads)} leads in your organization\n")

# Analyze current state
leads_with_email = [l for l in leads if l.email and l.email.strip()]
leads_without_email = [l for l in leads if not l.email or not l.email.strip()]
leads_with_website = [l for l in leads if l.website and l.website.strip()]

print(f"📈 CURRENT STATE:")
print(f"   Total leads: {len(leads)}")
print(f"   With email: {len(leads_with_email)}")
print(f"   Without email: {len(leads_without_email)}")
print(f"   With website: {len(leads_with_website)}")

# Test Hunter.io on leads WITHOUT emails but WITH websites
print("\n" + "=" * 70)
print("TESTING HUNTER.IO EMAIL SEARCH ON LEADS WITHOUT EMAILS")
print("=" * 70)

def extract_domain(website):
    """Extract clean domain from website URL"""
    if not website:
        return None
    # Remove protocol
    domain = re.sub(r'https?://', '', website)
    # Remove www.
    domain = re.sub(r'^www\.', '', domain)
    # Remove path
    domain = domain.split('/')[0]
    # Remove port
    domain = domain.split(':')[0]
    return domain.strip().lower()

tested_count = 0
found_emails = 0

for lead in leads_without_email[:5]:  # Test first 5 leads without email
    tested_count += 1
    
    print(f"\n{'─' * 70}")
    print(f"Lead #{lead.id}: {lead.first_name} {lead.last_name}")
    print(f"   Company: {lead.company or 'N/A'}")
    print(f"   Website: {lead.website or '❌ NO WEBSITE'}")
    print(f"   Current email: {lead.email or '❌ NONE'}")
    
    if not lead.website:
        print(f"   ⚠️  Cannot search - no website provided")
        continue
    
    # Extract domain
    domain = extract_domain(lead.website)
    print(f"   Domain: {domain}")
    
    # Search for emails using Hunter.io
    print(f"   🔍 Searching Hunter.io for emails...")
    emails = enrichment_service.hunter.domain_search(domain, limit=3)
    
    if emails:
        found_emails += 1
        print(f"   ✅ FOUND {len(emails)} EMAIL(S):")
        for idx, email_data in enumerate(emails, 1):
            print(f"      {idx}. {email_data.get('email')}")
            print(f"         Name: {email_data.get('first_name', '')} {email_data.get('last_name', '')}")
            print(f"         Position: {email_data.get('position', 'N/A')}")
            print(f"         Confidence: {email_data.get('confidence', 0)}%")
            print(f"         Verified: {'✅' if email_data.get('verified') else '❌'}")
    else:
        print(f"   ❌ No emails found for this domain")

# Test enrichment on a lead without email
print("\n" + "=" * 70)
print("TESTING FULL ENRICHMENT PROCESS (SIMULATES SCRAPING)")
print("=" * 70)

if leads_with_website and leads_without_email:
    # Find a lead with website but no email
    test_lead = None
    for lead in leads:
        if lead.website and (not lead.email or not lead.email.strip()):
            test_lead = lead
            break
    
    if test_lead:
        print(f"\n📋 Testing on: {test_lead.first_name} {test_lead.last_name}")
        print(f"   Company: {test_lead.company}")
        print(f"   Website: {test_lead.website}")
        
        # Prepare lead data as it would come from scraper
        lead_data = {
            "business_name": test_lead.company or f"{test_lead.first_name} {test_lead.last_name}",
            "website": test_lead.website,
            "phone": test_lead.phone,
            "first_name": test_lead.first_name,
            "last_name": test_lead.last_name
        }
        
        print(f"\n🔄 Running enrichment...")
        enriched = enrichment_service.enrich_lead(lead_data)
        
        print(f"\n✅ ENRICHMENT RESULT:")
        if enriched.get("email"):
            print(f"   Email found: {enriched['email']}")
            print(f"   Email verified: {enriched.get('email_verified', False)}")
            print(f"   Confidence: {enriched.get('email_confidence', 'N/A')}")
            print(f"   Verification score: {enriched.get('email_verification_score', 'N/A')}")
        else:
            print(f"   ❌ No email found")
        
        print(f"   Enrichment source: {enriched.get('enrichment_source', 'N/A')}")
        print(f"   Lead score would be: {enrichment_service.calculate_lead_score(enriched)}/100")

# Summary
print("\n" + "=" * 70)
print("SUMMARY")
print("=" * 70)

print(f"\n📊 RESULTS:")
print(f"   Leads tested: {tested_count}")
print(f"   Leads where Hunter.io found emails: {found_emails}")
print(f"   Success rate: {(found_emails/tested_count*100) if tested_count > 0 else 0:.1f}%")

print(f"\n💡 INSIGHTS:")
if found_emails == 0:
    print("   ⚠️  Hunter.io couldn't find emails for tested domains")
    print("   Reasons:")
    print("      - Domains might be small businesses not in Hunter.io database")
    print("      - Domains might not have public email patterns")
    print("      - Companies might use contact forms instead of public emails")
    print("\n   ✅ This is NORMAL for:")
    print("      - Local small businesses")
    print("      - New/young companies")
    print("      - Companies with strict email privacy")
    print("\n   💡 Hunter.io works BEST for:")
    print("      - Large/established companies")
    print("      - Tech companies")
    print("      - Companies with public-facing teams")
else:
    print(f"   ✅ Hunter.io successfully found emails for {found_emails}/{tested_count} leads")
    print("   ✅ Email enrichment is working during lead scraping")

print(f"\n🎯 RECOMMENDATION:")
if len(leads_with_website) > len(leads_with_email):
    print("   Consider running enrichment on existing leads:")
    print("   - Many leads have websites but no emails")
    print("   - Hunter.io could potentially find more emails")
    print("   - Run: python enrich_existing_leads.py")
else:
    print("   ✅ Most leads with websites already have emails")

db.close()

print("\n" + "=" * 70)

#!/usr/bin/env python3
"""
Test quota endpoint data
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.core.database import SessionLocal
from app.models.organization import Organization
from app.models.lead import Lead
from app.models.email_send import EmailSend
from app.models.campaign import Campaign

db = SessionLocal()

print("\n" + "="*70)
print("  🔍 QUOTA MANAGEMENT DATA VERIFICATION")
print("="*70)

# Get all organizations
organizations = db.query(Organization).all()
print(f"\n📊 Total Organizations: {len(organizations)}")

quotas = []
total_leads_all_orgs = 0

for org in organizations:
    # Count leads
    leads_count = db.query(Lead).filter(Lead.organization_id == org.id).count()
    total_leads_all_orgs += leads_count
    
    # Count emails (with error handling)
    emails_count = 0
    try:
        emails_count = db.query(EmailSend).join(Campaign).filter(
            Campaign.organization_id == org.id
        ).count()
    except:
        pass
    
    lead_limit = org.lead_generation_limit or 1000
    email_limit = org.email_sending_limit or 1000
    
    lead_usage_pct = round((leads_count / lead_limit) * 100, 2) if lead_limit > 0 else 0
    email_usage_pct = round((emails_count / email_limit) * 100, 2) if email_limit > 0 else 0
    
    status = "Normal"
    if lead_usage_pct > 90 or email_usage_pct > 90:
        status = "Exceeded"
    elif lead_usage_pct > 70 or email_usage_pct > 70:
        status = "High Usage"
    
    quotas.append({
        "organization_id": org.id,
        "organization_name": org.name,
        "lead_generation_limit": lead_limit,
        "leads_generated": leads_count,
        "lead_usage_percentage": lead_usage_pct,
        "email_sending_limit": email_limit,
        "emails_sent": emails_count,
        "email_usage_percentage": email_usage_pct,
        "status": status,
        "is_active": org.is_active
    })

print(f"📈 Total Leads Across All Organizations: {total_leads_all_orgs}")
print(f"🟢 Organizations with Normal Usage: {len([q for q in quotas if q['status'] == 'Normal'])}")
print(f"🟡 Organizations with High Usage (>70%): {len([q for q in quotas if q['status'] == 'High Usage'])}")
print(f"🔴 Organizations Exceeded (>90%): {len([q for q in quotas if q['status'] == 'Exceeded'])}")

print("\n📋 Sample Quota Data (First 5 Organizations):")
for quota in quotas[:5]:
    print(f"\n   {quota['organization_name']} (ID: {quota['organization_id']})")
    print(f"   - Leads: {quota['leads_generated']}/{quota['lead_generation_limit']} ({quota['lead_usage_percentage']}%)")
    print(f"   - Emails: {quota['emails_sent']}/{quota['email_sending_limit']} ({quota['email_usage_percentage']}%)")
    print(f"   - Status: {quota['status']}")

print("\n" + "="*70)
print("  🎯 EXPECTED DASHBOARD DISPLAY")
print("="*70)
print(f"\nTotal Organizations: {len(quotas)}")
print(f"High Usage (>70%): {len([q for q in quotas if q['lead_usage_percentage'] >= 70 or q['email_usage_percentage'] >= 70])}")
print(f"Exceeded (>90%): {len([q for q in quotas if q['lead_usage_percentage'] >= 90 or q['email_usage_percentage'] >= 90])}")
print(f"Total Leads: {total_leads_all_orgs}")

print("\n✅ API Endpoint: /api/v1/super-admin/quotas")
print("✅ This data should now appear on the Quota Management dashboard!")

db.close()

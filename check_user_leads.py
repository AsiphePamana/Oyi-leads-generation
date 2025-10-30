#!/usr/bin/env python3
import sys
sys.path.insert(0, '.')

from app.core.database import SessionLocal
from app.models.lead import Lead
from app.models.campaign import Campaign

db = SessionLocal()

# Get latest campaign
campaign = db.query(Campaign).filter(Campaign.name == 'sdw').first()

if not campaign:
    print("Campaign 'sdw' not found!")
    sys.exit(1)

print("=" * 70)
print(f"CHECKING LEADS FOR CAMPAIGN: {campaign.name}")
print("=" * 70)

print(f"\nOrganization ID: {campaign.organization_id}")
print(f"Target lead IDs from campaign: {campaign.target_lead_ids}")

# Get all leads for this org
all_leads = db.query(Lead).filter(Lead.organization_id == campaign.organization_id).all()
print(f"\n📊 TOTAL LEADS IN ORG: {len(all_leads)}")

# Leads with email
leads_with_email = [l for l in all_leads if l.email and l.email.strip()]
print(f"   With email: {len(leads_with_email)}")

# Leads with verified email
leads_verified = [l for l in leads_with_email if l.email_verification_status in ['valid', 'accept_all', None]]
print(f"   With verified email (valid/accept_all/None): {len(leads_verified)}")

# Check which leads were selected
if campaign.target_lead_ids:
    print(f"\n📋 SELECTED LEADS: {len(campaign.target_lead_ids)}")
    for lead_id in campaign.target_lead_ids[:10]:  # Show first 10
        lead = db.query(Lead).filter(Lead.id == lead_id).first()
        if lead:
            status = "✅" if lead.email and lead.email.strip() else "❌"
            verification = lead.email_verification_status or "None"
            print(f"   {status} ID {lead.id}: {lead.full_name} - {lead.email} [{verification}]")
else:
    print("\n❌ NO LEADS SELECTED IN CAMPAIGN!")

db.close()

print("\n" + "=" * 70)

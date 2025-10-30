#!/usr/bin/env python3
import sys
sys.path.insert(0, '.')

from app.core.database import SessionLocal
from app.models.campaign import Campaign
from app.models.user import User
from app.models.lead import Lead
from app.models.user_organization import UserOrganization

db = SessionLocal()

print("=" * 60)
print("COMPREHENSIVE DIAGNOSTIC TEST")
print("=" * 60)

# Check user
user = db.query(User).filter(User.email == 'vukile@sics.co.za').first()
if user:
    print(f"\n✅ USER FOUND:")
    print(f"   ID: {user.id}")
    print(f"   Email: {user.email}")
    
    # Get user's organizations
    user_orgs = db.query(UserOrganization).filter(UserOrganization.user_id == user.id).all()
    org_ids = [uo.organization_id for uo in user_orgs]
    print(f"   Organization IDs: {org_ids}")
else:
    print("\n❌ USER NOT FOUND!")
    sys.exit(1)

# Check all campaigns
print(f"\n📊 ALL CAMPAIGNS IN DATABASE:")
all_campaigns = db.query(Campaign).order_by(Campaign.created_at.desc()).all()
print(f"   Total: {len(all_campaigns)}")

for c in all_campaigns:
    print(f"\n   Campaign ID: {c.id}")
    print(f"     Name: {c.name}")
    print(f"     Status: {c.status}")
    print(f"     Organization ID: {c.organization_id}")
    print(f"     Created by: {c.created_by_id}")
    print(f"     Total recipients: {c.total_recipients}")
    print(f"     Created at: {c.created_at}")
    
    # Check if this user should see this campaign
    if c.organization_id in org_ids:
        print(f"     ✅ Belongs to user's org")
    else:
        print(f"     ❌ Different org (user has {org_ids})")

# Check leads for all user's orgs
print(f"\n📊 LEADS CHECK:")
for org_id in org_ids:
    total_leads = db.query(Lead).filter(Lead.organization_id == org_id).count()
    leads_with_email = db.query(Lead).filter(
        Lead.organization_id == org_id,
        Lead.email.isnot(None),
        Lead.email != ""
    ).count()
    
    print(f"\n   Organization {org_id}:")
    print(f"     Total leads: {total_leads}")
    print(f"     Leads with email: {leads_with_email}")
    print(f"     Leads without email: {total_leads - leads_with_email}")

db.close()

print("\n" + "=" * 60)
print("TEST COMPLETE")
print("=" * 60)

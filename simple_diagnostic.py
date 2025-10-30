#!/usr/bin/env python3
import sys
sys.path.insert(0, '.')

from app.core.database import SessionLocal
from app.models.campaign import Campaign
from app.models.user import User
from app.models.lead import Lead

db = SessionLocal()

print("=" * 70)
print("CAMPAIGN DIAGNOSTIC TEST")
print("=" * 70)

# Find user
user = db.query(User).filter(User.email == 'vukile@sics.co.za').first()
if not user:
    print("❌ User not found!")
    sys.exit(1)

print(f"\n✅ USER: {user.email} (ID: {user.id})")

# Find all campaigns
all_campaigns = db.query(Campaign).order_by(Campaign.created_at.desc()).all()
print(f"\n📊 TOTAL CAMPAIGNS IN DATABASE: {len(all_campaigns)}\n")

if len(all_campaigns) == 0:
    print("   ⚠️  No campaigns found in database at all!")
else:
    for c in all_campaigns:
        print(f"   Campaign #{c.id}:")
        print(f"      Name: '{c.name}'")
        print(f"      Status: {c.status}")
        print(f"      Organization ID: {c.organization_id}")
        print(f"      Created by user ID: {c.created_by_id}")
        if c.created_by_id == user.id:
            print(f"      ✅ Created by YOU")
        print(f"      Recipients: {c.total_recipients}")
        print(f"      Created: {c.created_at}")
        print()

# Check campaigns created by this user
user_campaigns = db.query(Campaign).filter(Campaign.created_by_id == user.id).all()
print(f"\n📧 CAMPAIGNS CREATED BY YOU: {len(user_campaigns)}")
if len(user_campaigns) > 0:
    for c in user_campaigns:
        print(f"   #{c.id}: {c.name} ({c.status})")

# Check leads
all_leads = db.query(Lead).all()
leads_with_email = db.query(Lead).filter(
    Lead.email.isnot(None),
    Lead.email != ""
).all()

print(f"\n👥 LEADS:")
print(f"   Total in database: {len(all_leads)}")
print(f"   With email: {len(leads_with_email)}")
print(f"   Without email: {len(all_leads) - len(leads_with_email)}")

db.close()

print("\n" + "=" * 70)
print("DIAGNOSTIC COMPLETE")
print("=" * 70)

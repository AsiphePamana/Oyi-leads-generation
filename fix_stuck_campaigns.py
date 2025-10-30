#!/usr/bin/env python3
"""
Fix campaigns stuck in RUNNING status that should be COMPLETED
"""
import sys
sys.path.insert(0, '.')

from datetime import datetime, timezone
from app.core.database import SessionLocal
from app.models.campaign import Campaign, CampaignStatus

db = SessionLocal()

print("=" * 70)
print("FIXING STUCK CAMPAIGNS")
print("=" * 70)

# Find campaigns that are RUNNING but have sent all emails
stuck_campaigns = db.query(Campaign).filter(
    Campaign.status == CampaignStatus.RUNNING,
    Campaign.emails_sent >= Campaign.total_recipients,
    Campaign.total_recipients > 0
).all()

print(f"\n📊 Found {len(stuck_campaigns)} campaigns stuck in RUNNING status:\n")

fixed_count = 0

for campaign in stuck_campaigns:
    print(f"Campaign #{campaign.id}: {campaign.name}")
    print(f"   Status: {campaign.status}")
    print(f"   Progress: {campaign.emails_sent}/{campaign.total_recipients} (100%)")
    print(f"   Started: {campaign.started_at}")
    
    # Mark as completed
    campaign.status = CampaignStatus.COMPLETED
    campaign.completed_at = datetime.now(timezone.utc)
    
    print(f"   ✅ Marked as COMPLETED")
    print(f"   Completed at: {campaign.completed_at}")
    print()
    
    fixed_count += 1

if fixed_count > 0:
    db.commit()
    print("=" * 70)
    print(f"✅ Fixed {fixed_count} campaigns!")
    print("=" * 70)
else:
    print("=" * 70)
    print("✅ No stuck campaigns found - all good!")
    print("=" * 70)

db.close()

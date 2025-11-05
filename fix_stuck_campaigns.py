#!/usr/bin/env python3
"""
Fix campaigns stuck in RUNNING status that should be COMPLETED or FAILED
Now handles campaigns with failed emails properly
"""
import sys
sys.path.insert(0, '.')

from datetime import datetime, timezone
from app.core.database import SessionLocal
from app.models.campaign import Campaign, CampaignStatus
from app.models.email_send import EmailSend

db = SessionLocal()

print("=" * 80)
print("🔧 FIXING STUCK CAMPAIGNS (With emails_failed Support)")
print("=" * 80)

# Find all RUNNING campaigns
running_campaigns = db.query(Campaign).filter(
    Campaign.status == CampaignStatus.RUNNING
).all()

print(f"\n📊 Found {len(running_campaigns)} campaigns in RUNNING status\n")

fixed_count = 0
completed_count = 0
failed_count = 0

for campaign in running_campaigns:
    # Calculate total processed emails
    total_processed = campaign.emails_sent + campaign.emails_failed + campaign.emails_bounced
    
    # Check if all emails have been processed
    if total_processed >= campaign.total_recipients and campaign.total_recipients > 0:
        print(f"🔍 Campaign #{campaign.id}: {campaign.name}")
        print(f"   Current Status: {campaign.status}")
        print(f"   Recipients: {campaign.total_recipients}")
        print(f"   Sent: {campaign.emails_sent}")
        print(f"   Failed: {campaign.emails_failed}")
        print(f"   Bounced: {campaign.emails_bounced}")
        print(f"   Total Processed: {total_processed}/{campaign.total_recipients}")
        
        # Determine final status
        if campaign.emails_sent > 0:
            # At least some emails sent successfully
            campaign.status = CampaignStatus.COMPLETED
            campaign.completed_at = datetime.now(timezone.utc)
            print(f"   ✅ Marking as: COMPLETED (partial success)")
            completed_count += 1
        else:
            # All emails failed
            campaign.status = CampaignStatus.FAILED
            campaign.completed_at = datetime.now(timezone.utc)
            print(f"   ❌ Marking as: FAILED (all emails failed)")
            failed_count += 1
        
        print()
        fixed_count += 1
    else:
        # Check if it's genuinely stuck (no recent activity)
        from datetime import timedelta
        
        # Count pending emails
        pending_emails = db.query(EmailSend).filter(
            EmailSend.campaign_id == campaign.id,
            EmailSend.status.in_(['pending', 'sending'])
        ).count()
        
        if pending_emails == 0 and campaign.started_at:
            # No pending emails but still running - might be stuck
            time_since_start = datetime.now(timezone.utc) - campaign.started_at
            
            if time_since_start > timedelta(hours=1):  # Running for over 1 hour with no pending emails
                print(f"⚠️  Campaign #{campaign.id}: {campaign.name}")
                print(f"   Status: RUNNING (possibly stuck)")
                print(f"   Processed: {total_processed}/{campaign.total_recipients}")
                print(f"   Pending emails: {pending_emails}")
                print(f"   Time since start: {time_since_start}")
                print(f"   💡 This campaign may need manual review")
                print()

if fixed_count > 0:
    db.commit()
    print("=" * 80)
    print(f"✅ SUCCESS! Fixed {fixed_count} campaigns:")
    print(f"   - Completed: {completed_count}")
    print(f"   - Failed: {failed_count}")
    print("=" * 80)
else:
    print("=" * 80)
    print("✅ No stuck campaigns found - all good!")
    print("=" * 80)

db.close()

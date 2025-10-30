#!/usr/bin/env python3
"""
Create a test campaign and monitor it in real-time
"""
import sys
sys.path.insert(0, '.')

import time
import json
from datetime import datetime
from app.core.database import SessionLocal
from app.models.campaign import Campaign, CampaignStatus, CampaignType
from app.models.lead import Lead
from app.models.user import User
from app.workers.campaign_tasks import start_campaign

db = SessionLocal()

print("=" * 70)
print("🚀 CREATING TEST CAMPAIGN")
print("=" * 70)

# Get user
user = db.query(User).filter(User.email == 'vukile@sics.co.za').first()
if not user:
    print("❌ User not found!")
    sys.exit(1)

print(f"\n✅ USER: {user.email} (ID: {user.id})")

# Get a lead with email
lead = db.query(Lead).filter(
    Lead.organization_id == 17,
    Lead.email.isnot(None),
    Lead.email != ""
).first()

if not lead:
    print("❌ No leads with email found!")
    sys.exit(1)

print(f"✅ LEAD: {lead.first_name} {lead.last_name} ({lead.email})")

# Create campaign
print(f"\n{'─' * 70}")
print("📧 CREATING CAMPAIGN...")
print(f"{'─' * 70}")

campaign_name = f"Test Campaign {datetime.now().strftime('%H:%M:%S')}"

campaign = Campaign(
    name=campaign_name,
    description="Automated test campaign to verify all fixes",
    campaign_type=CampaignType.ONE_TIME,
    subject="Test Email - System Verification",
    body=f"Hello {{{{first_name}}}},\n\nThis is an automated test email sent at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}.\n\nIf you receive this, the email campaign system is working correctly!\n\nBest regards,\nOYI Drive Team",
    send_immediately=True,
    target_lead_ids=json.dumps([lead.id]),
    batch_size=50,
    batch_delay_minutes=5,
    created_by_id=user.id,
    organization_id=17,
    status=CampaignStatus.DRAFT
)

db.add(campaign)
db.commit()
db.refresh(campaign)

print(f"✅ Campaign created!")
print(f"   ID: {campaign.id}")
print(f"   Name: {campaign.name}")
print(f"   Status: {campaign.status}")
print(f"   Send immediately: {campaign.send_immediately}")
print(f"   Target leads: {json.loads(campaign.target_lead_ids)}")

# Change status to SCHEDULED (like the API does)
print(f"\n{'─' * 70}")
print("⏰ SCHEDULING CAMPAIGN...")
print(f"{'─' * 70}")

campaign.status = CampaignStatus.SCHEDULED
campaign.scheduled_at = datetime.now()
db.commit()

print(f"✅ Campaign scheduled!")
print(f"   Status: {campaign.status}")
print(f"   Scheduled at: {campaign.scheduled_at}")

# Queue Celery task
print(f"\n{'─' * 70}")
print("🔄 STARTING CELERY TASK...")
print(f"{'─' * 70}")

task = start_campaign.delay(campaign.id)
print(f"✅ Celery task queued!")
print(f"   Task ID: {task.id}")

# Monitor campaign status in real-time
print(f"\n{'─' * 70}")
print("📊 MONITORING CAMPAIGN STATUS (Real-time)")
print(f"{'─' * 70}")
print("\nWaiting for Celery task to execute...\n")

max_wait = 30  # Wait up to 30 seconds
start_time = time.time()
last_status = None

while (time.time() - start_time) < max_wait:
    # Refresh campaign from database
    db.expire(campaign)
    db.refresh(campaign)
    
    elapsed = int(time.time() - start_time)
    
    # Only print if something changed
    current_status = {
        'status': str(campaign.status),
        'recipients': campaign.total_recipients,
        'sent': campaign.emails_sent,
        'delivered': campaign.emails_delivered
    }
    
    if current_status != last_status:
        print(f"[{elapsed}s] Status: {campaign.status}")
        print(f"      Recipients: {campaign.total_recipients}")
        print(f"      Emails sent: {campaign.emails_sent}")
        print(f"      Emails delivered: {campaign.emails_delivered}")
        
        if campaign.started_at:
            print(f"      Started at: {campaign.started_at}")
        
        print()
        last_status = current_status
    
    # Check if campaign completed
    if campaign.status == CampaignStatus.RUNNING and campaign.emails_sent > 0:
        print("✅ CAMPAIGN IS RUNNING AND SENDING EMAILS!")
        break
    
    if campaign.status == CampaignStatus.COMPLETED:
        print("✅ CAMPAIGN COMPLETED!")
        break
    
    if campaign.status == CampaignStatus.FAILED:
        print("❌ CAMPAIGN FAILED!")
        break
    
    time.sleep(1)

# Final status
print(f"\n{'═' * 70}")
print("📋 FINAL CAMPAIGN STATUS")
print(f"{'═' * 70}")

db.refresh(campaign)

print(f"\n✅ Campaign ID: {campaign.id}")
print(f"   Name: {campaign.name}")
print(f"   Status: {campaign.status}")
print(f"   Total recipients: {campaign.total_recipients}")
print(f"   Emails sent: {campaign.emails_sent}")
print(f"   Emails delivered: {campaign.emails_delivered}")
print(f"   Emails opened: {campaign.emails_opened}")
print(f"   Created at: {campaign.created_at}")
print(f"   Started at: {campaign.started_at}")

# Check email send records
from app.models.email_send import EmailSend

email_sends = db.query(EmailSend).filter(EmailSend.campaign_id == campaign.id).all()
print(f"\n📨 Email Send Records: {len(email_sends)}")
for es in email_sends:
    print(f"   → To: {es.recipient_email}")
    print(f"     Status: {es.status}")
    print(f"     Sent at: {es.sent_at}")

db.close()

print(f"\n{'═' * 70}")
print("✅ TEST COMPLETE!")
print(f"{'═' * 70}")

print("\n🎯 WHAT TO DO NEXT:")
print("   1. Check your email inbox at: admin@sics.co.za")
print("   2. You should have received: 'Test Email - System Verification'")
print("   3. Refresh your browser at: http://192.168.0.145:3001/campaigns")
print("   4. You should see the campaign with correct stats!")
print("\n✅ If you received the email, EVERYTHING IS WORKING! 🎉")
print()

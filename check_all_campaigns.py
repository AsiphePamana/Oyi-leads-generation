#!/usr/bin/env python3
import sys
sys.path.insert(0, '.')

from app.core.database import SessionLocal
from app.models.campaign import Campaign
from app.models.email_send import EmailSend
from sqlalchemy import desc

db = SessionLocal()

print("=" * 70)
print("CHECKING ALL CAMPAIGNS")
print("=" * 70)

# Get all campaigns for organization 17
campaigns = db.query(Campaign).filter(Campaign.organization_id == 17).order_by(desc(Campaign.created_at)).all()

print(f"\n📊 Found {len(campaigns)} campaigns\n")

for campaign in campaigns:
    print(f"{'─' * 70}")
    print(f"Campaign #{campaign.id}: {campaign.name}")
    print(f"   Status: {campaign.status}")
    print(f"   Created: {campaign.created_at}")
    print(f"   Started: {campaign.started_at}")
    print(f"   Send immediately: {campaign.send_immediately}")
    print(f"   Total recipients: {campaign.total_recipients}")
    print(f"   Emails sent: {campaign.emails_sent}")
    print(f"   Emails delivered: {campaign.emails_delivered}")
    print(f"   Emails opened: {campaign.emails_opened}")
    
    # Check email sends
    email_sends = db.query(EmailSend).filter(EmailSend.campaign_id == campaign.id).all()
    print(f"   Email send records: {len(email_sends)}")
    for es in email_sends:
        print(f"      - To: {es.recipient_email}, Status: {es.status}")
    print()

db.close()

print("=" * 70)

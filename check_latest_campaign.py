#!/usr/bin/env python3
import sys
sys.path.insert(0, '.')

from app.core.database import SessionLocal
from app.models.campaign import Campaign
from app.models.email_send import EmailSend
from sqlalchemy import desc

db = SessionLocal()

print("=" * 70)
print("CHECKING LATEST CAMPAIGN")
print("=" * 70)

# Get most recent campaign
latest = db.query(Campaign).order_by(desc(Campaign.created_at)).first()

if latest:
    print(f"\n📧 LATEST CAMPAIGN:")
    print(f"   ID: {latest.id}")
    print(f"   Name: {latest.name}")
    print(f"   Status: {latest.status}")
    print(f"   Organization ID: {latest.organization_id}")
    print(f"   Created by: {latest.created_by_id}")
    print(f"   Total recipients: {latest.total_recipients}")
    print(f"   Emails sent: {latest.emails_sent}")
    print(f"   Send immediately: {latest.send_immediately}")
    print(f"   Created at: {latest.created_at}")
    print(f"   Started at: {latest.started_at}")
    
    # Check email sends
    email_sends = db.query(EmailSend).filter(EmailSend.campaign_id == latest.id).all()
    print(f"\n📨 EMAIL SEND RECORDS: {len(email_sends)}")
    for es in email_sends:
        print(f"   - To: {es.recipient_email}, Status: {es.status}")
else:
    print("\n❌ No campaigns found!")

db.close()

print("\n" + "=" * 70)

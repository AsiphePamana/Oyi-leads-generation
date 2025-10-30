#!/usr/bin/env python3
import sys
sys.path.insert(0, '.')

from app.core.database import SessionLocal
from app.models.lead import Lead

db = SessionLocal()

lead = db.query(Lead).filter(Lead.id == 82).first()

if lead:
    print("=" * 70)
    print(f"LEAD #{lead.id}")
    print("=" * 70)
    print(f"Name: {lead.first_name} {lead.last_name}")
    print(f"Email: {lead.email}")
    print(f"Company: {lead.company}")
    print(f"Organization ID: {lead.organization_id}")
    print(f"Has email: {'✅ YES' if lead.email and lead.email.strip() else '❌ NO'}")
    print("=" * 70)
else:
    print("Lead #82 not found!")

db.close()

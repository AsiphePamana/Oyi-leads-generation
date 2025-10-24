#!/usr/bin/env python3
"""
Quick SMTP Fix - Save Asiphe's SMTP settings directly
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from app.core.database import SessionLocal
from app.models.user import User, UserRole

db = SessionLocal()

# Get super admin
admin = db.query(User).filter(User.email == "superadmin@sics.co.za").first()

if admin:
    # Save SMTP settings (from UI screenshot)
    admin.smtp_host = "mail.sics.co.za"
    admin.smtp_port = 587
    admin.smtp_username = "asiphe.pamana@sics.co.za"
    admin.smtp_password = input("Enter SMTP password: ").strip()
    admin.smtp_use_tls = True
    admin.smtp_use_ssl = False
    admin.email_from_name = "Asiphe"
    admin.email_from_address = "asiphe.pamana@sics.co.za"
    
    db.commit()
    
    print(f"\n✅ SMTP configured for {admin.email}")
    print("Run: python test_admin_smtp.py to verify")
else:
    print("❌ Admin not found")

db.close()

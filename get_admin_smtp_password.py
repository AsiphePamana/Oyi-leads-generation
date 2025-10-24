#!/usr/bin/env python3
"""
Get Admin SMTP Password from Database
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from app.core.database import SessionLocal
from app.models.user import User

db = SessionLocal()

admin = db.query(User).filter(User.id == 6).first()

if admin:
    print(f"\nAdmin: {admin.email}")
    print(f"SMTP Host: {admin.smtp_host}")
    print(f"SMTP Username: {admin.smtp_username}")
    print(f"SMTP Password: {admin.smtp_password}")
else:
    print("Admin not found")

db.close()

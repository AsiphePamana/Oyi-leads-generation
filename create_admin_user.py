#!/usr/bin/env python3
"""
Create admin@sics.co.za user account
"""

from app.core.database import SessionLocal
from app.models.user import User, UserRole
from app.core.security import get_password_hash

db = SessionLocal()

# Check if user exists
email = "admin@sics.co.za"
existing = db.query(User).filter(User.email == email).first()

if existing:
    print(f"❌ User already exists: {email}")
    print(f"   Role: {existing.role}")
    print(f"   Active: {existing.is_active}")
    print(f"   Verified: {existing.is_email_verified}")
else:
    # Create new admin user
    user = User(
        email=email,
        password_hash=get_password_hash("Oyintando@33"),
        first_name="Admin",
        last_name="User",
        role=UserRole.SUPER_ADMIN,
        is_active=True,
        is_email_verified=True
    )
    db.add(user)
    db.commit()
    print(f"✅ Created super admin: {email}")
    print(f"   Password: Oyintando@33")
    print(f"   Role: SUPER_ADMIN")

db.close()

#!/usr/bin/env python3
"""
Fix admin@sics.co.za - Verify email & promote to super admin
"""

from app.core.database import SessionLocal
from app.models.user import User, UserRole
from app.core.security import get_password_hash

db = SessionLocal()

email = "admin@sics.co.za"
user = db.query(User).filter(User.email == email).first()

if user:
    print(f"Found user: {email}")
    print(f"  Current Role: {user.role}")
    print(f"  Email Verified: {user.is_email_verified}")
    print()
    
    # Fix the user
    user.role = UserRole.SUPER_ADMIN
    user.is_email_verified = True
    user.is_active = True
    user.password_hash = get_password_hash("Oyintando@33")  # Reset password
    
    db.commit()
    
    print("✅ FIXED!")
    print(f"  New Role: {user.role}")
    print(f"  Email Verified: {user.is_email_verified}")
    print(f"  Password: Oyintando@33")
    print()
    print("🎉 You can now login with:")
    print(f"   Email: {email}")
    print(f"   Password: Oyintando@33")
else:
    print(f"❌ User not found: {email}")

db.close()

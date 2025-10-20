#!/usr/bin/env python3
"""Reset admin password"""
import sys
sys.path.insert(0, '/home/asiphepamana/Documents/Development/Oyi Lead Generation/Oyi-backend/Oyi-leads-generation')

from app.core.database import SessionLocal
from app.models.user import User
from app.core.security import get_password_hash

def reset_admin_password():
    db = SessionLocal()
    try:
        # Find admin user
        admin = db.query(User).filter(User.email == "admin@sics.co.za").first()
        if not admin:
            print("Admin user not found!")
            return
        
        # Set new password
        new_password = "Admin@123"
        admin.password_hash = get_password_hash(new_password)
        db.commit()
        
        print(f"✅ Password reset successfully for {admin.email}")
        print(f"   New password: {new_password}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    reset_admin_password()

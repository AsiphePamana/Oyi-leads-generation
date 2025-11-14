#!/usr/bin/env python3
"""
Fix User Login Issues
Manually verify email and optionally update email address
"""
import sys
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.user import User

def fix_user_login():
    """Fix login issues for the user"""
    print("🔧 Fixing User Login Issues")
    print("=" * 40)
    
    db = next(get_db())
    
    try:
        # Find the user
        user = db.query(User).filter(User.email == 'asiphe.pamana@powersourceelect.co.za').first()
        
        if not user:
            print("❌ User not found!")
            return
        
        print(f"✅ Found user: {user.email}")
        print(f"   Current status: Active={user.is_active}, Verified={user.is_email_verified}")
        print()
        
        # Option 1: Verify email
        if not user.is_email_verified:
            print("🔧 Fixing email verification...")
            user.is_email_verified = True
            db.commit()
            print("✅ Email verification set to True")
        
        # Option 2: Update email address (if needed)
        update_email = input("Do you want to update email to 'lina@powersourceelect.co.za'? (y/n): ").lower()
        
        if update_email == 'y':
            # Check if new email already exists
            existing = db.query(User).filter(User.email == 'lina@powersourceelect.co.za').first()
            if existing:
                print("❌ Email 'lina@powersourceelect.co.za' already exists!")
            else:
                user.email = 'lina@powersourceelect.co.za'
                db.commit()
                print("✅ Email updated to 'lina@powersourceelect.co.za'")
        
        # Final status
        db.refresh(user)
        print()
        print("📋 Final user status:")
        print(f"   Email: {user.email}")
        print(f"   Active: {user.is_active}")
        print(f"   Verified: {user.is_email_verified}")
        print()
        print("✅ User should now be able to login!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        db.rollback()
    finally:
        db.close()

def create_new_user():
    """Create a new user with the desired email"""
    print("🆕 Creating New User")
    print("=" * 30)
    
    from app.core.security import get_password_hash
    from app.models.user import UserRole
    
    db = next(get_db())
    
    try:
        # Check if email exists
        existing = db.query(User).filter(User.email == 'lina@powersourceelect.co.za').first()
        if existing:
            print("❌ User with email 'lina@powersourceelect.co.za' already exists!")
            return
        
        # Get password
        password = input("Enter password for new user: ")
        if len(password) < 6:
            print("❌ Password must be at least 6 characters")
            return
        
        # Create new user
        new_user = User(
            email='lina@powersourceelect.co.za',
            password_hash=get_password_hash(password),
            first_name='Lina',
            last_name='Power Source',
            company_name='Power Source Elect',
            role=UserRole.MEMBER,
            is_active=True,
            is_email_verified=True  # Skip email verification
        )
        
        db.add(new_user)
        db.commit()
        
        print("✅ New user created successfully!")
        print(f"   Email: {new_user.email}")
        print(f"   ID: {new_user.id}")
        print("   Email verification: Enabled")
        print("   User can now login immediately!")
        
    except Exception as e:
        print(f"❌ Error creating user: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    print("Login Fix Options:")
    print("1. Fix existing user (verify email + optionally change email)")
    print("2. Create new user with 'lina@powersourceelect.co.za'")
    
    choice = input("Choose option (1 or 2): ")
    
    if choice == "1":
        fix_user_login()
    elif choice == "2":
        create_new_user()
    else:
        print("Invalid choice")

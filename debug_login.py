#!/usr/bin/env python3
"""
Login Debug Script
Diagnose login issues for specific user
"""
import sys
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.user import User
from app.core.security import verify_password

def debug_user_login(email: str, password: str):
    """Debug login issues for a specific user"""
    print(f"🔍 Debugging login for: {email}")
    print("=" * 50)
    
    # Get database session
    db = next(get_db())
    
    try:
        # 1. Check if user exists
        user = db.query(User).filter(User.email == email).first()
        
        if not user:
            print("❌ ISSUE FOUND: User not found in database")
            print(f"   Email '{email}' does not exist")
            return
        
        print("✅ User found in database")
        print(f"   User ID: {user.id}")
        print(f"   Email: {user.email}")
        print(f"   First Name: {user.first_name}")
        print(f"   Last Name: {user.last_name}")
        print(f"   Role: {user.role}")
        print()
        
        # 2. Check if user is active
        print(f"🔍 Checking user status...")
        print(f"   Is Active: {user.is_active}")
        if not user.is_active:
            print("❌ ISSUE FOUND: User account is inactive")
            return
        else:
            print("✅ User account is active")
        
        # 3. Check email verification status
        print(f"   Is Email Verified: {user.is_email_verified}")
        if not user.is_email_verified:
            print("❌ ISSUE FOUND: Email is not verified")
            print("   This would cause a 403 error, not 401")
            print("   But the frontend might show 'Incorrect email or password'")
        else:
            print("✅ Email is verified")
        
        print()
        
        # 4. Check password verification
        print(f"🔍 Checking password verification...")
        print(f"   Stored password hash: {user.password_hash[:50]}...")
        
        try:
            password_valid = verify_password(password, user.password_hash)
            print(f"   Password verification result: {password_valid}")
            
            if not password_valid:
                print("❌ ISSUE FOUND: Password does not match")
                print("   The stored hash doesn't match the provided password")
            else:
                print("✅ Password is correct")
        except Exception as e:
            print(f"❌ ISSUE FOUND: Password verification failed with error: {e}")
            print("   This could be due to encoding issues or corrupted hash")
        
        print()
        
        # 5. Summary
        print("📋 SUMMARY:")
        if user and user.is_active and user.is_email_verified and verify_password(password, user.password_hash):
            print("✅ All checks passed - login should work")
            print("   If still getting error, check frontend/network issues")
        else:
            print("❌ Issues found that would prevent login:")
            if not user:
                print("   - User does not exist")
            if user and not user.is_active:
                print("   - User account is inactive")
            if user and not user.is_email_verified:
                print("   - Email is not verified (would show different error)")
            if user and not verify_password(password, user.password_hash):
                print("   - Password is incorrect or hash is corrupted")
        
    except Exception as e:
        print(f"❌ Database error: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    # Use the email from the screenshot
    email = "lina@powersourceelect.co.za"
    
    # You'll need to provide the password
    if len(sys.argv) > 1:
        password = sys.argv[1]
    else:
        password = input("Enter the password to test: ")
    
    debug_user_login(email, password)

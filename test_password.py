#!/usr/bin/env python3
"""Test password verification for a user"""

from app.core.database import SessionLocal
from app.models.user import User
from app.core.security import verify_password, get_password_hash

def test_user_password(email: str, test_password: str):
    """Test if a password works for a user"""
    db = SessionLocal()
    try:
        # Find user
        user = db.query(User).filter(User.email == email).first()
        
        if not user:
            print(f"❌ User not found: {email}")
            return
        
        print(f"✅ User found: {email}")
        print(f"   - Active: {user.is_active}")
        print(f"   - Role: {user.role}")
        print(f"   - Password hash: {user.password_hash[:50]}...")
        
        # Test password
        is_valid = verify_password(test_password, user.password_hash)
        
        if is_valid:
            print(f"✅ Password is CORRECT!")
        else:
            print(f"❌ Password is INCORRECT!")
            print(f"\nTrying to reset password to: {test_password}")
            
            # Reset password
            new_hash = get_password_hash(test_password)
            user.password_hash = new_hash
            db.commit()
            
            print(f"✅ Password reset successfully!")
            print(f"   New hash: {new_hash[:50]}...")
            
            # Verify new password
            is_valid_now = verify_password(test_password, user.password_hash)
            if is_valid_now:
                print(f"✅ New password verified successfully!")
            else:
                print(f"❌ New password verification failed!")
                
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 3:
        print("Usage: python test_password.py <email> <password>")
        print("\nExample: python test_password.py billy@sics.co.za mypassword")
        sys.exit(1)
    
    email = sys.argv[1]
    password = sys.argv[2]
    
    test_user_password(email, password)

#!/usr/bin/env python3
"""
Test login functionality
"""
import sys
from app.core.database import get_db
from app.models.user import User
from app.core.security import verify_password, get_password_hash

def test_user_exists():
    """Check if user exists in database"""
    db = next(get_db())
    
    try:
        # Check for user
        user = db.query(User).filter(User.email == "support@sics.co.za").first()
        
        if user:
            print(f"✅ User found:")
            print(f"   Email: {user.email}")
            print(f"   Name: {user.first_name} {user.last_name}")
            print(f"   Active: {user.is_active}")
            print(f"   Has password: {bool(user.password_hash)}")
            
            # Test password verification
            test_password = "testpassword"
            if verify_password(test_password, user.password_hash):
                print(f"   ✅ Password 'testpassword' is correct")
            else:
                print(f"   ❌ Password 'testpassword' is incorrect")
                print(f"   Try creating a new user or resetting password")
        else:
            print(f"❌ User 'support@sics.co.za' not found in database")
            print(f"\nAvailable users:")
            users = db.query(User).limit(5).all()
            for u in users:
                print(f"   - {u.email}")
            
            if not users:
                print(f"   No users in database. You need to register first!")
                
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    test_user_exists()

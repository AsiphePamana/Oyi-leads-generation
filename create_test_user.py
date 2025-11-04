"""
Create Test User for Package Request Testing
"""

import sys
from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.models.user import User
from app.core.security import get_password_hash

def create_test_user():
    """Create a test user"""
    db: Session = SessionLocal()
    
    try:
        email = "testuser@example.com"
        password = "Test123!@#"
        
        print("=" * 60)
        print("CREATE TEST USER")
        print("=" * 60)
        print(f"\nEmail: {email}")
        print(f"Password: {password}")
        
        # Check if user exists
        user = db.query(User).filter(User.email == email).first()
        
        if user:
            print(f"\n✅ User already exists (ID: {user.id})")
            print("Updating password...")
            
            # Update password
            user.password_hash = get_password_hash(password)
            user.is_active = True
            user.is_email_verified = True
            
            db.commit()
            print("✅ User password updated")
            
        else:
            print("\n🆕 Creating new test user...")
            
            # Create new user
            from app.models.user import UserRole
            user = User(
                email=email,
                password_hash=get_password_hash(password),
                first_name="Test",
                last_name="User",
                company_name="Test Company",
                role=UserRole.MEMBER,
                is_active=True,
                is_email_verified=True
            )
            
            db.add(user)
            db.commit()
            db.refresh(user)
            
            print(f"✅ Test user created (ID: {user.id})")
        
        print("\n" + "=" * 60)
        print("TEST USER DETAILS")
        print("=" * 60)
        print(f"ID: {user.id}")
        print(f"Email: {user.email}")
        print(f"Role: {user.role}")
        print(f"Is Active: {user.is_active}")
        print(f"Is Verified: {user.is_email_verified}")
        print("=" * 60)
        
        print("\n✅ Test user ready!")
        print("\nYou can now use these credentials:")
        print(f"  Email: {email}")
        print(f"  Password: {password}")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error creating test user: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
        return False
    finally:
        db.close()


if __name__ == "__main__":
    success = create_test_user()
    sys.exit(0 if success else 1)

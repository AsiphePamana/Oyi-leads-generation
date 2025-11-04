"""
Setup Super Admin: asiphe.pamana@sics.co.za
Password: Oyintando@33
"""

import sys
from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.models.user import User
from app.core.security import get_password_hash

def setup_super_admin():
    """Create or update super admin user"""
    db: Session = SessionLocal()
    
    try:
        email = "asiphe.pamana@sics.co.za"
        password = "Oyintando@33"
        
        print("=" * 60)
        print("SETUP SUPER ADMIN")
        print("=" * 60)
        print(f"\nEmail: {email}")
        print(f"Password: {'*' * len(password)}")
        
        # Check if user exists
        user = db.query(User).filter(User.email == email).first()
        
        if user:
            print(f"\n✅ User already exists (ID: {user.id})")
            print("Updating user to Super Admin...")
            
            # Update to super admin
            from app.models.user import UserRole
            user.role = UserRole.SUPER_ADMIN
            user.is_active = True
            user.is_email_verified = True
            
            # Update password
            user.password_hash = get_password_hash(password)
            
            db.commit()
            print("✅ User updated to Super Admin")
            
        else:
            print("\n🆕 Creating new Super Admin user...")
            
            # Create new super admin
            from app.models.user import UserRole
            user = User(
                email=email,
                password_hash=get_password_hash(password),
                first_name="Asiphe",
                last_name="Pamana",
                company_name="SICS",
                role=UserRole.SUPER_ADMIN,
                is_active=True,
                is_email_verified=True
            )
            
            db.add(user)
            db.commit()
            db.refresh(user)
            
            print(f"✅ Super Admin created (ID: {user.id})")
        
        print("\n" + "=" * 60)
        print("SUPER ADMIN DETAILS")
        print("=" * 60)
        print(f"ID: {user.id}")
        print(f"Email: {user.email}")
        print(f"First Name: {getattr(user, 'first_name', 'N/A')}")
        print(f"Last Name: {getattr(user, 'last_name', 'N/A')}")
        print(f"Role: {user.role}")
        print(f"Is Active: {user.is_active}")
        print(f"Is Verified: {user.is_email_verified}")
        print("=" * 60)
        
        print("\n✅ Super Admin setup complete!")
        print("\nYou can now log in with:")
        print(f"  Email: {email}")
        print(f"  Password: Oyintando@33")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error setting up super admin: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
        return False
    finally:
        db.close()


if __name__ == "__main__":
    success = setup_super_admin()
    sys.exit(0 if success else 1)

#!/usr/bin/env python3
"""
Setup Super Admin User
Creates or updates asiphe.pamana@sics.co.za as super admin
Run this on production to set up the super admin account
"""

from app.core.database import SessionLocal
from app.models.user import User, UserRole
from app.core.security import get_password_hash

def setup_super_admin():
    """Create or update super admin user"""
    db = SessionLocal()
    
    # Super admin credentials
    SUPER_ADMIN_EMAIL = "asiphe.pamana@sics.co.za"
    SUPER_ADMIN_PASSWORD = "Oyintando@33"
    
    print("=" * 70)
    print("  SETTING UP SUPER ADMIN")
    print("=" * 70)
    print(f"\nEmail: {SUPER_ADMIN_EMAIL}")
    
    try:
        # Check if user exists
        user = db.query(User).filter(User.email == SUPER_ADMIN_EMAIL).first()
        
        if user:
            print(f"\n✅ User found (ID: {user.id})")
            print(f"   Current role: {user.role.value if hasattr(user.role, 'value') else user.role}")
            
            # Update to super admin
            user.role = UserRole.SUPER_ADMIN
            user.password_hash = get_password_hash(SUPER_ADMIN_PASSWORD)
            user.is_active = True
            user.is_email_verified = True
            
            db.commit()
            
            print(f"\n✅ UPDATED TO SUPER ADMIN!")
            print(f"   Email: {user.email}")
            print(f"   Role: {user.role.value}")
            print(f"   Is Active: {user.is_active}")
            print(f"   Email Verified: {user.is_email_verified}")
            print(f"   Password: Updated")
            
        else:
            print(f"\n⚠️  User not found. Creating new super admin...")
            
            # Create new super admin
            new_user = User(
                email=SUPER_ADMIN_EMAIL,
                password_hash=get_password_hash(SUPER_ADMIN_PASSWORD),
                first_name="Asiphe",
                last_name="Pamana",
                company_name="SICS Digital Agency",
                role=UserRole.SUPER_ADMIN,
                is_active=True,
                is_email_verified=True
            )
            
            db.add(new_user)
            db.commit()
            db.refresh(new_user)
            
            print(f"\n✅ SUPER ADMIN CREATED!")
            print(f"   ID: {new_user.id}")
            print(f"   Email: {new_user.email}")
            print(f"   Role: {new_user.role.value}")
            print(f"   Is Active: {new_user.is_active}")
            print(f"   Email Verified: {new_user.is_email_verified}")
        
        # Verify the setup
        print(f"\n" + "=" * 70)
        print("  VERIFICATION")
        print("=" * 70)
        
        # Re-fetch user to verify
        user = db.query(User).filter(User.email == SUPER_ADMIN_EMAIL).first()
        
        if user and user.role == UserRole.SUPER_ADMIN:
            print(f"\n✅ SUCCESS! Super admin is set up correctly!")
            print(f"\n📋 Login Credentials:")
            print(f"   Email: {SUPER_ADMIN_EMAIL}")
            print(f"   Password: {SUPER_ADMIN_PASSWORD}")
            print(f"\n🌐 Production URL:")
            print(f"   https://oyi-frontend-v2r6.onrender.com/login")
            print(f"\n✅ After login, user will be redirected to:")
            print(f"   https://oyi-frontend-v2r6.onrender.com/super-admin")
            
            return True
        else:
            print(f"\n❌ FAILED! Something went wrong.")
            return False
            
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        db.rollback()
        import traceback
        traceback.print_exc()
        return False
    finally:
        db.close()
    
    print(f"\n" + "=" * 70)

if __name__ == "__main__":
    success = setup_super_admin()
    exit(0 if success else 1)

"""
Setup Super Admin Users
Promotes asiphe.pamana@sics.co.za and lawrence@sics.co.za to Super Admin
"""

from sqlalchemy import text
from app.core.database import SessionLocal
from app.models.user import User, UserRole
from app.core.security import get_password_hash

SUPER_ADMIN_EMAILS = [
    "asiphe.pamana@sics.co.za",
    "lawrence@sics.co.za"
]

def setup_super_admins():
    """Setup Super Admin users"""
    db = SessionLocal()
    
    print("=" * 60)
    print("👑 SETTING UP SUPER ADMINS")
    print("=" * 60)
    
    for email in SUPER_ADMIN_EMAILS:
        print(f"\n🔍 Checking {email}...")
        
        # Check if user exists
        user = db.query(User).filter(User.email == email).first()
        
        if user:
            # User exists, promote to Super Admin
            old_role = user.role.value
            user.role = UserRole.SUPER_ADMIN
            db.commit()
            
            print(f"  ✅ Promoted existing user")
            print(f"     Old role: {old_role}")
            print(f"     New role: {user.role.value}")
        else:
            # User doesn't exist, create new Super Admin
            print(f"  ⚠️  User not found. Creating new Super Admin...")
            
            # Generate a temporary password (user should change it)
            temp_password = "ChangeMe123!"
            
            name_parts = email.split('@')[0].replace('.', ' ').title().split()
            first_name = name_parts[0] if len(name_parts) > 0 else ""
            last_name = name_parts[1] if len(name_parts) > 1 else ""
            
            new_user = User(
                email=email,
                password_hash=get_password_hash(temp_password),
                first_name=first_name,
                last_name=last_name,
                role=UserRole.SUPER_ADMIN,
                is_active=True,
                is_email_verified=True
            )
            
            db.add(new_user)
            db.commit()
            db.refresh(new_user)
            
            print(f"  ✅ Created new Super Admin")
            print(f"     Email: {email}")
            print(f"     Temporary Password: {temp_password}")
            print(f"     ⚠️  IMPORTANT: Change password after first login!")
    
    db.close()
    
    print("\n" + "=" * 60)
    print("✅ SUPER ADMIN SETUP COMPLETE!")
    print("=" * 60)
    
    # List all Super Admins
    db = SessionLocal()
    super_admins = db.query(User).filter(User.role == UserRole.SUPER_ADMIN).all()
    
    print(f"\n📋 Super Admin Users ({len(super_admins)}):")
    for admin in super_admins:
        print(f"  👑 {admin.email}")
    
    db.close()
    
    print("\n🎯 Next Steps:")
    print("1. Login with Super Admin credentials")
    print("2. Access package management: GET /api/v1/super-admin/packages")
    print("3. Initialize API quotas: POST /api/v1/super-admin/usage/initialize")
    print("4. Manage trial periods and packages")
    
    print("\n📖 API Documentation: http://localhost:8000/docs")

if __name__ == "__main__":
    try:
        setup_super_admins()
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()

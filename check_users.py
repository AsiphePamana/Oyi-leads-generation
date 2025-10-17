"""
Check users and their roles in the database
"""

from app.core.database import SessionLocal
from app.models.user import User, UserRole

def check_users():
    print("\n🔍 Checking Users in Database...")
    db = SessionLocal()
    
    users = db.query(User).all()
    
    if not users:
        print("  ❌ No users found in database!")
        print("\n  You need to create a Super Admin user first.")
        print("  Options:")
        print("  1. Use signup endpoint: POST /api/v1/auth/signup")
        print("  2. Create manually in database")
        return False
    
    print(f"\n  Found {len(users)} user(s):")
    
    super_admins = []
    admins = []
    members = []
    
    for user in users:
        role_emoji = "👑" if user.role == UserRole.SUPER_ADMIN else "🔧" if user.role == UserRole.ADMIN else "👤"
        print(f"  {role_emoji} {user.email} - Role: {user.role.value}")
        
        if user.role == UserRole.SUPER_ADMIN:
            super_admins.append(user)
        elif user.role == UserRole.ADMIN:
            admins.append(user)
        else:
            members.append(user)
    
    print(f"\n  📊 Summary:")
    print(f"     Super Admins: {len(super_admins)}")
    print(f"     Admins: {len(admins)}")
    print(f"     Members: {len(members)}")
    
    if not super_admins:
        print("\n  ⚠️  WARNING: No Super Admin found!")
        print("  Package management requires Super Admin role.")
        print("\n  To create Super Admin:")
        print("  1. Update existing user role in database")
        print("  2. Or create new Super Admin user")
    
    db.close()
    return len(super_admins) > 0

def create_super_admin_sql():
    """Generate SQL to create or update Super Admin"""
    print("\n" + "="*60)
    print("📝 SQL TO CREATE/UPDATE SUPER ADMIN")
    print("="*60)
    
    print("\n-- Option 1: Update existing user to Super Admin")
    print("UPDATE users SET role = 'SUPER_ADMIN' WHERE email = 'your_email@example.com';")
    
    print("\n-- Option 2: Check current roles")
    print("SELECT id, email, role FROM users;")
    
    print("\n-- Option 3: Update by ID")
    print("UPDATE users SET role = 'SUPER_ADMIN' WHERE id = 1;")
    
    print("\n" + "="*60)

if __name__ == "__main__":
    has_super_admin = check_users()
    
    if not has_super_admin:
        create_super_admin_sql()
        print("\n⚠️  Action Required: Create a Super Admin user to access package management")
    else:
        print("\n✅ Super Admin exists! You can now:")
        print("   1. Login as Super Admin")
        print("   2. Access package management endpoints")
        print("   3. Initialize API quotas")

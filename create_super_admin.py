"""
Create Super Admin User
Promotes an existing user to Super Admin role
"""

from sqlalchemy import text
from app.core.database import SessionLocal
from app.models.user import User, UserRole

def list_users():
    """List all users"""
    db = SessionLocal()
    users = db.query(User).all()
    
    print("\n📋 Current Users:")
    for i, user in enumerate(users, 1):
        print(f"  {i}. {user.email} (ID: {user.id}) - Role: {user.role.value}")
    
    db.close()
    return users

def promote_to_super_admin(user_id: int):
    """Promote user to Super Admin"""
    db = SessionLocal()
    
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        print(f"❌ User with ID {user_id} not found")
        db.close()
        return False
    
    old_role = user.role.value
    user.role = UserRole.SUPER_ADMIN
    db.commit()
    
    print(f"\n✅ Successfully promoted {user.email}")
    print(f"   Old role: {old_role}")
    print(f"   New role: {user.role.value}")
    
    db.close()
    return True

def main():
    print("=" * 60)
    print("👑 CREATE SUPER ADMIN")
    print("=" * 60)
    
    users = list_users()
    
    if not users:
        print("\n❌ No users found. Create a user first via signup.")
        return
    
    print("\n" + "=" * 60)
    print("Enter the ID of the user to promote to Super Admin:")
    print("(Or press Enter to promote the first user)")
    print("=" * 60)
    
    choice = input("\nUser ID: ").strip()
    
    if not choice:
        # Promote first user
        user_id = users[0].id
        print(f"\nPromoting first user (ID: {user_id})...")
    else:
        try:
            user_id = int(choice)
        except ValueError:
            print("❌ Invalid ID")
            return
    
    success = promote_to_super_admin(user_id)
    
    if success:
        print("\n" + "=" * 60)
        print("✅ SUPER ADMIN CREATED!")
        print("=" * 60)
        print("\nYou can now:")
        print("1. Login with this user's credentials")
        print("2. Access Super Admin endpoints")
        print("3. Manage packages and API quotas")
        print("\nTest the endpoint:")
        print("curl http://localhost:8000/api/v1/super-admin/packages \\")
        print("  -H 'Authorization: Bearer YOUR_TOKEN'")

if __name__ == "__main__":
    main()

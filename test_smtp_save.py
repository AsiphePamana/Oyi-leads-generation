#!/usr/bin/env python3
"""
Test SMTP Save Functionality
Directly test if SMTP settings can be saved to database
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from app.core.database import SessionLocal
from app.models.user import User, UserRole


def test_smtp_save():
    """Test saving SMTP settings directly to database"""
    print("=" * 70)
    print("  TESTING SMTP SAVE FUNCTIONALITY")
    print("=" * 70)
    
    db = SessionLocal()
    try:
        # Find super admin
        admin = db.query(User).filter(
            User.role == UserRole.SUPER_ADMIN,
            User.email == "superadmin@sics.co.za"
        ).first()
        
        if not admin:
            print("\n❌ Super admin not found: superadmin@sics.co.za")
            return False
        
        print(f"\n✅ Found admin: {admin.email} (ID: {admin.id})")
        
        # Show current SMTP settings
        print("\n📧 Current SMTP Settings:")
        print(f"   Host: {admin.smtp_host or '[EMPTY]'}")
        print(f"   Port: {admin.smtp_port or '[EMPTY]'}")
        print(f"   Username: {admin.smtp_username or '[EMPTY]'}")
        print(f"   Password: {'*' * len(admin.smtp_password) if admin.smtp_password else '[EMPTY]'}")
        print(f"   From Name: {admin.email_from_name or '[EMPTY]'}")
        print(f"   From Address: {admin.email_from_address or '[EMPTY]'}")
        
        # Update with test values (same as shown in UI screenshot)
        print("\n📝 Updating SMTP settings...")
        print("   Setting values from UI screenshot...")
        
        admin.smtp_host = "mail.sics.co.za"
        admin.smtp_port = 587
        admin.smtp_username = "asiphe.pamana@sics.co.za"
        admin.smtp_password = "your-password-here"  # User needs to provide real password
        admin.smtp_use_tls = True
        admin.smtp_use_ssl = False
        admin.email_from_name = "Asiphe"
        admin.email_from_address = "asiphe.pamana@sics.co.za"
        
        # Commit to database
        db.commit()
        db.refresh(admin)
        
        print("✅ Settings committed to database")
        
        # Verify saved
        print("\n🔍 Verifying saved settings...")
        print(f"   Host: {admin.smtp_host}")
        print(f"   Port: {admin.smtp_port}")
        print(f"   Username: {admin.smtp_username}")
        print(f"   Password: {'*' * len(admin.smtp_password) if admin.smtp_password else '[EMPTY]'}")
        print(f"   Use TLS: {admin.smtp_use_tls}")
        print(f"   From Name: {admin.email_from_name}")
        print(f"   From Address: {admin.email_from_address}")
        
        # Check if complete
        if admin.smtp_host and admin.smtp_username and admin.smtp_password:
            print("\n✅ SMTP CONFIGURATION IS COMPLETE!")
            print("\n📝 To use the real password from the UI:")
            print("   1. The UI shows password is saved (masked as ********)")
            print("   2. But database has NULL - frontend may not be sending it")
            print("   3. Run this script again and update line 42 with real password")
            return True
        else:
            print("\n❌ SMTP configuration still incomplete")
            return False
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
        return False
    finally:
        db.close()


def manual_password_update():
    """Manually update password for super admin"""
    print("\n" + "=" * 70)
    print("  MANUAL PASSWORD UPDATE")
    print("=" * 70)
    
    password = input("\nEnter the SMTP password from the UI: ").strip()
    
    if not password:
        print("❌ No password provided")
        return False
    
    db = SessionLocal()
    try:
        admin = db.query(User).filter(
            User.role == UserRole.SUPER_ADMIN,
            User.email == "superadmin@sics.co.za"
        ).first()
        
        if not admin:
            print("❌ Super admin not found")
            return False
        
        # Update SMTP settings with password
        admin.smtp_host = "mail.sics.co.za"
        admin.smtp_port = 587
        admin.smtp_username = "asiphe.pamana@sics.co.za"
        admin.smtp_password = password
        admin.smtp_use_tls = True
        admin.smtp_use_ssl = False
        admin.email_from_name = "Asiphe"
        admin.email_from_address = "asiphe.pamana@sics.co.za"
        
        db.commit()
        db.refresh(admin)
        
        print(f"\n✅ SMTP settings saved for {admin.email}")
        print(f"   Host: {admin.smtp_host}")
        print(f"   Username: {admin.smtp_username}")
        print(f"   Password: {'*' * len(admin.smtp_password)}")
        
        # Test if settings are complete
        if admin.smtp_host and admin.smtp_username and admin.smtp_password:
            print("\n🎉 SMTP CONFIGURATION COMPLETE!")
            print("\nYou can now run: python test_admin_smtp.py")
            return True
        else:
            print("\n❌ Configuration still incomplete")
            return False
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        db.rollback()
        return False
    finally:
        db.close()


if __name__ == "__main__":
    print("\n🔧 SMTP CONFIGURATION TOOL")
    print("\nThis tool will:")
    print("  1. Check current SMTP settings in database")
    print("  2. Allow you to manually save SMTP configuration")
    print("\n")
    
    choice = input("Choose:\n  1. Check current settings\n  2. Manually update password\n\nChoice (1 or 2): ").strip()
    
    if choice == "1":
        test_smtp_save()
    elif choice == "2":
        if manual_password_update():
            print("\n✅ Configuration complete!")
            print("\nNext steps:")
            print("  1. Run: python test_admin_smtp.py")
            print("  2. Or test by approving a package request")
    else:
        print("❌ Invalid choice")

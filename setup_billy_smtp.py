#!/usr/bin/env python3
"""
Setup Billy's SMTP Configuration
Configure SMTP settings for billy@sics.co.za
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from app.core.database import SessionLocal
from app.models.user import User


def main():
    print("=" * 70)
    print("  SETUP BILLY'S SMTP CONFIGURATION")
    print("=" * 70)
    
    db = SessionLocal()
    
    try:
        # Get Billy's account
        billy = db.query(User).filter(User.email == "billy@sics.co.za").first()
        
        if not billy:
            print("\n❌ Billy's account not found: billy@sics.co.za")
            print("   Create the account first")
            return
        
        print(f"\n✅ Found user: {billy.email} (ID: {billy.id})")
        
        # Show current settings
        print(f"\n📧 Current SMTP Settings:")
        print(f"   Host: {billy.smtp_host or '[NOT SET]'}")
        print(f"   Port: {billy.smtp_port or '[NOT SET]'}")
        print(f"   Username: {billy.smtp_username or '[NOT SET]'}")
        print(f"   Password: {'*' * len(billy.smtp_password) if billy.smtp_password else '[NOT SET]'}")
        print(f"   From Name: {billy.email_from_name or '[NOT SET]'}")
        print(f"   From Email: {billy.email_from_address or '[NOT SET]'}")
        
        # Get password
        print(f"\n🔐 Enter Billy's SMTP Password:")
        print(f"   Email: billy@sics.co.za")
        print(f"   Host: mail.sics.co.za")
        password = input("   Password: ").strip()
        
        if not password:
            print("\n❌ No password provided. Cancelled.")
            return
        
        # Update SMTP settings
        print(f"\n📝 Updating SMTP settings...")
        
        billy.smtp_host = "mail.sics.co.za"
        billy.smtp_port = 587
        billy.smtp_username = "billy@sics.co.za"
        billy.smtp_password = password
        billy.smtp_use_tls = True
        billy.smtp_use_ssl = False
        billy.email_from_name = "Billy"
        billy.email_from_address = "billy@sics.co.za"
        
        db.commit()
        db.refresh(billy)
        
        print(f"\n✅ SMTP configured successfully!")
        
        # Verify
        print(f"\n🔍 Verification:")
        print(f"   Host: {billy.smtp_host}")
        print(f"   Port: {billy.smtp_port}")
        print(f"   Username: {billy.smtp_username}")
        print(f"   Password: {'*' * 8} (saved)")
        print(f"   From Name: {billy.email_from_name}")
        print(f"   From Email: {billy.email_from_address}")
        
        print(f"\n" + "=" * 70)
        print(f"  NEXT STEP")
        print(f"=" * 70)
        print(f"\nRun test:")
        print(f"  ./venv/bin/python test_team_invitation.py")
        print(f"\n" + "=" * 70)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    
    finally:
        db.close()


if __name__ == "__main__":
    main()

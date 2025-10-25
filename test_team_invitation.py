#!/usr/bin/env python3
"""
Test Team Invitation Email
Test if invitation emails use the sender's personal SMTP settings
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from app.core.database import SessionLocal
from app.models.user import User
from app.core.email import EmailService


def main():
    print("=" * 70)
    print("  TEAM INVITATION EMAIL TEST")
    print("=" * 70)
    
    db = SessionLocal()
    
    try:
        # Get Billy's account
        billy = db.query(User).filter(User.email == "billy@sics.co.za").first()
        
        if not billy:
            print("\n❌ Billy's account not found!")
            print("   Create billy@sics.co.za account first")
            return
        
        print(f"\n✅ Found user: {billy.email} (ID: {billy.id})")
        print(f"\n📧 Billy's SMTP Configuration:")
        print(f"   Host: {billy.smtp_host or '[NOT SET]'}")
        print(f"   Port: {billy.smtp_port or '[NOT SET]'}")
        print(f"   Username: {billy.smtp_username or '[NOT SET]'}")
        print(f"   Password: {'✓ SET' if billy.smtp_password else '❌ NOT SET'}")
        print(f"   From Name: {billy.email_from_name or '[NOT SET]'}")
        print(f"   From Email: {billy.email_from_address or '[NOT SET]'}")
        
        # Check if SMTP is configured
        if not (billy.smtp_host and billy.smtp_username and billy.smtp_password):
            print(f"\n⚠️  Billy's SMTP is NOT configured!")
            print(f"\nTo configure Billy's SMTP, run:")
            print(f"  UPDATE users SET")
            print(f"    smtp_host = 'mail.sics.co.za',")
            print(f"    smtp_port = 587,")
            print(f"    smtp_username = 'billy@sics.co.za',")
            print(f"    smtp_password = 'Billy_Password_Here',")
            print(f"    smtp_use_tls = true,")
            print(f"    email_from_name = 'Billy',")
            print(f"    email_from_address = 'billy@sics.co.za'")
            print(f"  WHERE email = 'billy@sics.co.za';")
            print(f"\nFor now, will use SYSTEM SMTP as fallback.")
        
        # Test sending invitation
        test_email = input("\n📧 Enter recipient email (e.g., test@example.com): ").strip()
        
        if not test_email:
            print("❌ No email provided")
            return
        
        print(f"\n📨 Sending test invitation...")
        print(f"   From: {billy.email} (using Billy's SMTP)")
        print(f"   To: {test_email}")
        
        success = EmailService.send_organization_invitation(
            email=test_email,
            token="test-token-12345",
            organization_name="Test Organization",
            invited_by_name=f"{billy.first_name or 'Billy'} {billy.last_name or ''}".strip(),
            role="MEMBER",
            message="This is a test invitation to verify SMTP configuration works!",
            sender_user=billy  # Use Billy's SMTP
        )
        
        if success:
            print(f"\n✅ Invitation sent successfully!")
            print(f"\n📬 Check inbox: {test_email}")
            print(f"\nExpected:")
            print(f"  From: {billy.email_from_address or 'Billy <billy@sics.co.za>'}")
            print(f"  Subject: Invitation to join Test Organization")
            print(f"  Body: Contains invitation link")
        else:
            print(f"\n❌ Failed to send invitation")
            print(f"   Check logs for details")
        
        print("\n" + "=" * 70)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        db.close()


if __name__ == "__main__":
    main()

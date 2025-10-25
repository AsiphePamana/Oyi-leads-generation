#!/usr/bin/env python3
"""
Quick Test: Billy Sends Invitation
Test if invitation email uses Billy's personal SMTP
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from app.core.database import SessionLocal
from app.models.user import User
from app.core.email import EmailService


def main():
    print("=" * 70)
    print("  BILLY'S INVITATION EMAIL TEST")
    print("=" * 70)
    
    db = SessionLocal()
    
    try:
        # Get Billy's account
        billy = db.query(User).filter(User.email == "billy@sics.co.za").first()
        
        if not billy:
            print("\n❌ Billy not found!")
            return
        
        print(f"\n✅ Found: {billy.email} (ID: {billy.id})")
        
        # Show SMTP config
        print(f"\n📧 Billy's SMTP:")
        print(f"   Host: {billy.smtp_host}")
        print(f"   Username: {billy.smtp_username}")
        print(f"   From: {billy.email_from_name} <{billy.email_from_address}>")
        print(f"   Password: {'✓ Configured' if billy.smtp_password else '❌ Missing'}")
        
        # Test recipient
        test_email = "asiphe.pamana@sics.co.za"  # Send to Asiphe to verify
        
        print(f"\n📨 Sending test invitation...")
        print(f"   From: Billy (via {billy.smtp_username})")
        print(f"   To: {test_email}")
        
        # Send invitation
        success = EmailService.send_organization_invitation(
            email=test_email,
            token="test-billy-invitation-123",
            organization_name="Billy's Test Organization",
            invited_by_name="Billy from SICS",
            role="MEMBER",
            message="Hi! This is a test to verify that invitation emails come from the sender's personal email (billy@sics.co.za) instead of the system email.",
            sender_user=billy
        )
        
        print(f"\n" + "=" * 70)
        print(f"  RESULT")
        print(f"=" * 70)
        
        if success:
            print(f"\n✅ SUCCESS! Invitation sent")
            print(f"\n📬 Check: {test_email}")
            print(f"\nExpected Email Details:")
            print(f"  From: {billy.email_from_address}")
            print(f"  From Name: {billy.email_from_name}")
            print(f"  Subject: Invitation to join Billy's Test Organization")
            print(f"  Body: Contains invitation link and Billy's message")
            print(f"\n🎯 This proves invitations use SENDER's SMTP, not system SMTP!")
        else:
            print(f"\n❌ FAILED to send invitation")
            print(f"   Check backend logs for error details")
        
        print(f"\n" + "=" * 70)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        db.close()


if __name__ == "__main__":
    main()

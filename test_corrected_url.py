#!/usr/bin/env python3
"""
Test invitation with corrected FRONTEND_URL (port 3001)
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.core.config import settings
from app.core.email import EmailService

def main():
    print("\n" + "="*70)
    print("  📧 TEST: Corrected Frontend URL")
    print("="*70)
    
    print("\n📋 Current Configuration:")
    print(f"   FRONTEND_URL: {settings.FRONTEND_URL}")
    
    if ":3001" in settings.FRONTEND_URL:
        print("   ✅ Correct port (3001)")
    else:
        print("   ❌ Wrong port (should be 3001)")
        return 1
    
    # Send test invitation with corrected URL
    test_email = "reedmasemola2@gmail.com"
    invitation_link = f"{settings.FRONTEND_URL}/accept-invite?token=CORRECTED-TEST-TOKEN-123"
    
    print(f"\n📨 Sending test invitation to: {test_email}")
    print(f"🔗 Invitation link: {invitation_link}")
    print("\n⏳ Sending email...")
    
    try:
        result = EmailService.send_team_invitation(
            to_email=test_email,
            first_name="Reed",
            invited_by_name="YuY Yep",
            organization_name="REA",
            invitation_link=invitation_link,
            message="This is a corrected invitation with the proper frontend URL (port 3001)."
        )
        
        if result:
            print("\n" + "="*70)
            print("  ✅ EMAIL SENT SUCCESSFULLY WITH CORRECTED URL!")
            print("="*70)
            print(f"\n  📧 Email sent to: {test_email}")
            print(f"  🔗 Link now uses: {settings.FRONTEND_URL}")
            print(f"  ✅ Port 3001 (CORRECT)")
            print(f"\n  📂 Check inbox for new invitation")
            print(f"  🖱️  Click the link - it should work now!")
            print("\n" + "="*70)
            return 0
        else:
            print("\n❌ Failed to send email")
            return 1
            
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())

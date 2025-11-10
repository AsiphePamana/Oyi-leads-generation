#!/usr/bin/env python3
"""
Direct Email Test - Test SMTP configuration by sending a test email
"""
import sys
import os

# Add the app directory to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.core.config import settings
from app.core.email import EmailService

def main():
    print("\n" + "="*70)
    print("  📧 DIRECT EMAIL TEST - Super Admin Invitation")
    print("="*70)
    
    # Display SMTP configuration
    print("\n📋 SMTP Configuration:")
    print(f"   Host: {settings.SYSTEM_SMTP_HOST}")
    print(f"   Port: {settings.SYSTEM_SMTP_PORT}")
    print(f"   Username: {settings.SYSTEM_SMTP_USERNAME}")
    print(f"   Password: {'***' if settings.SYSTEM_SMTP_PASSWORD else '(not set)'}")
    print(f"   TLS: {settings.SYSTEM_SMTP_USE_TLS}")
    print(f"   Frontend URL: {settings.FRONTEND_URL}")
    
    # Test email details
    test_email = "lilitha@powersourceelect.co.za"
    invitation_link = f"{settings.FRONTEND_URL}/accept-super-admin-invite?token=TEST-TOKEN-12345"
    
    print(f"\n📨 Sending test invitation to: {test_email}")
    print(f"🔗 Invitation link: {invitation_link}")
    
    # Send Super Admin invitation
    print("\n⏳ Sending email...")
    
    try:
        result = EmailService.send_super_admin_invitation(
            to_email=test_email,
            invitation_link=invitation_link,
            invited_by_name="Test Admin",
            first_name="Lilitha",
            last_name="Test"
        )
        
        if result:
            print("\n" + "="*70)
            print("  ✅ EMAIL SENT SUCCESSFULLY!")
            print("="*70)
            print(f"\n  📧 Email sent to: {test_email}")
            print(f"  ⏰ Should arrive within 1-5 minutes")
            print(f"  📂 Check inbox (and spam folder)")
            print(f"\n  Expected email content:")
            print(f"  - Subject: Invitation to Become a Super Admin - OYI Drive")
            print(f"  - Recipient: Dear Lilitha,")
            print(f"  - Invitation link with correct domain (not localhost)")
            print(f"  - Expires in 7 days notice")
            print("\n" + "="*70)
            return 0
        else:
            print("\n" + "="*70)
            print("  ❌ EMAIL FAILED TO SEND")
            print("="*70)
            print("\n  Check the error messages above for details.")
            print("\n  Common issues:")
            print("  - Wrong SMTP username/password")
            print("  - SMTP server blocking connection")
            print("  - Firewall blocking port 587")
            print("  - Invalid email address")
            return 1
            
    except Exception as e:
        print("\n" + "="*70)
        print("  ❌ ERROR OCCURRED")
        print("="*70)
        print(f"\n  Error: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""
Email Configuration Test Script
Tests if SMTP is properly configured and can send emails
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from app.core.config import settings
from app.core.email import email_service
from app.services.enhanced_email_service import EnhancedEmailService


def print_header(title):
    """Print formatted header"""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)


def check_smtp_config():
    """Check if SMTP is configured"""
    print_header("STEP 1: CHECKING SMTP CONFIGURATION")
    
    print(f"\nSMTP Host: {settings.SMTP_HOST}")
    print(f"SMTP Port: {settings.SMTP_PORT}")
    print(f"SMTP Username: {settings.SMTP_USERNAME or '[NOT SET]'}")
    print(f"SMTP Password: {'*' * len(settings.SMTP_PASSWORD) if settings.SMTP_PASSWORD else '[NOT SET]'}")
    print(f"Use TLS: {settings.SMTP_USE_TLS}")
    print(f"Use SSL: {settings.SMTP_USE_SSL}")
    
    if not settings.SMTP_USERNAME or not settings.SMTP_PASSWORD:
        print("\n❌ SMTP NOT CONFIGURED!")
        print("\nTo fix:")
        print("1. Copy .env.example to .env")
        print("2. Add your SMTP_USERNAME and SMTP_PASSWORD")
        print("3. Restart this script")
        return False
    
    print("\n✅ SMTP configuration found")
    return True


def test_verification_email(test_email):
    """Test sending verification email"""
    print_header("STEP 2: TESTING VERIFICATION EMAIL")
    
    print(f"\nSending verification email to: {test_email}")
    
    try:
        success = email_service.send_verification_email(
            email=test_email,
            token="test-token-12345",
            user_name="Test User"
        )
        
        if success:
            print("✅ Verification email sent successfully!")
            print(f"   Check inbox: {test_email}")
            return True
        else:
            print("❌ Verification email failed")
            print("   Check SMTP credentials in .env file")
            return False
            
    except Exception as e:
        print(f"❌ Error sending verification email: {e}")
        return False


def test_system_smtp(test_email):
    """Test system SMTP"""
    print_header("STEP 3: TESTING SYSTEM SMTP")
    
    print(f"\nSending test email via system SMTP to: {test_email}")
    
    try:
        success = EnhancedEmailService.send_with_system_smtp(
            to_email=test_email,
            subject="Test Email - Oyi Lead Generation",
            body="This is a test email to verify SMTP configuration is working correctly.",
            html_body="<h1>Test Email</h1><p>This is a test email to verify SMTP configuration is working correctly.</p>"
        )
        
        if success:
            print("✅ System SMTP email sent successfully!")
            print(f"   Check inbox: {test_email}")
            return True
        else:
            print("❌ System SMTP failed")
            print("   Check SMTP credentials in .env file")
            return False
            
    except Exception as e:
        print(f"❌ Error sending system email: {e}")
        return False


def main():
    """Main test function"""
    print_header("EMAIL CONFIGURATION TEST")
    print("\nThis script will test if email sending is properly configured.")
    
    # Check SMTP config
    if not check_smtp_config():
        print("\n" + "=" * 60)
        print("  TEST ABORTED - SMTP NOT CONFIGURED")
        print("=" * 60)
        sys.exit(1)
    
    # Get test email
    print("\n" + "-" * 60)
    test_email = input("Enter your email address to receive test emails: ").strip()
    
    if not test_email or '@' not in test_email:
        print("❌ Invalid email address")
        sys.exit(1)
    
    print(f"\nTest emails will be sent to: {test_email}")
    input("Press Enter to continue...")
    
    # Run tests
    results = {
        "verification_email": test_verification_email(test_email),
        "system_smtp": test_system_smtp(test_email)
    }
    
    # Summary
    print_header("TEST SUMMARY")
    
    passed = sum(results.values())
    total = len(results)
    
    print(f"\nTests Passed: {passed}/{total}")
    print("\nResults:")
    print(f"  Verification Email: {'✅ PASS' if results['verification_email'] else '❌ FAIL'}")
    print(f"  System SMTP:        {'✅ PASS' if results['system_smtp'] else '❌ FAIL'}")
    
    if passed == total:
        print("\n🎉 ALL TESTS PASSED!")
        print("\nYour email configuration is working correctly.")
        print("You can now:")
        print("  - Register new users (they'll receive verification emails)")
        print("  - Create package requests (admins will receive notifications)")
    else:
        print("\n⚠️  SOME TESTS FAILED")
        print("\nTroubleshooting:")
        print("  1. Check SMTP credentials in .env file")
        print("  2. Verify Gmail App Password (if using Gmail)")
        print("  3. Check firewall/network settings")
        print("  4. See SMTP_SETUP_GUIDE.md for detailed help")
    
    print("\n" + "=" * 60)
    print("  Check your email inbox: " + test_email)
    print("=" * 60)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n❌ Test cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

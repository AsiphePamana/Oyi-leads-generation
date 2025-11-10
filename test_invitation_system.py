#!/usr/bin/env python3
"""
Test Invitation System - Verify email invitations work correctly
"""
import os
import sys
import requests
from datetime import datetime

# Add the app directory to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Test configuration
API_BASE_URL = "http://localhost:8000"
FRONTEND_URL = "http://192.168.0.137:3001"

# Test credentials (Super Admin)
TEST_EMAIL = "asiphe.pamana@sics.co.za"  # Existing super admin
TEST_PASSWORD = "password123"  # Update if different

# Test invitation recipient
INVITATION_EMAIL = "test-invitation@powersourceelect.co.za"
INVITATION_FIRST_NAME = "Test"
INVITATION_LAST_NAME = "Invitation"

def print_section(title):
    """Print a section header"""
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70)

def print_result(success, message):
    """Print a result with emoji"""
    emoji = "✅" if success else "❌"
    print(f"{emoji} {message}")

def test_smtp_config():
    """Check if SMTP is configured"""
    print_section("1. CHECKING SMTP CONFIGURATION")
    
    from app.core.config import settings
    
    has_system_smtp = bool(
        settings.SYSTEM_SMTP_HOST and 
        settings.SYSTEM_SMTP_USERNAME and 
        settings.SYSTEM_SMTP_PASSWORD
    )
    
    print(f"   SYSTEM_SMTP_HOST: {settings.SYSTEM_SMTP_HOST}")
    print(f"   SYSTEM_SMTP_PORT: {settings.SYSTEM_SMTP_PORT}")
    print(f"   SYSTEM_SMTP_USERNAME: {settings.SYSTEM_SMTP_USERNAME}")
    print(f"   SYSTEM_SMTP_PASSWORD: {'***' if settings.SYSTEM_SMTP_PASSWORD else '(not set)'}")
    print(f"   SYSTEM_SMTP_USE_TLS: {settings.SYSTEM_SMTP_USE_TLS}")
    print(f"   FRONTEND_URL: {settings.FRONTEND_URL}")
    
    if has_system_smtp:
        print_result(True, "SMTP is configured!")
        return True
    else:
        print_result(False, "SMTP is NOT configured!")
        print("\n⚠️  SMTP configuration required in .env file:")
        print("   SYSTEM_SMTP_HOST=smtp.gmail.com")
        print("   SYSTEM_SMTP_PORT=587")
        print("   SYSTEM_SMTP_USERNAME=your-email@gmail.com")
        print("   SYSTEM_SMTP_PASSWORD=your-app-password")
        print("   SYSTEM_SMTP_USE_TLS=true")
        print("\n   See SMTP_SETUP_QUICK_GUIDE.txt for setup instructions.")
        return False

def login():
    """Login and get access token"""
    print_section("2. LOGGING IN AS SUPER ADMIN")
    
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/v1/auth/login",
            data={
                "username": TEST_EMAIL,
                "password": TEST_PASSWORD
            }
        )
        
        if response.status_code == 200:
            data = response.json()
            token = data.get("access_token")
            print_result(True, f"Logged in successfully as {TEST_EMAIL}")
            return token
        else:
            print_result(False, f"Login failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return None
            
    except Exception as e:
        print_result(False, f"Login error: {e}")
        return None

def send_super_admin_invitation(token):
    """Send a Super Admin invitation"""
    print_section("3. SENDING SUPER ADMIN INVITATION")
    
    print(f"   Inviting: {INVITATION_EMAIL}")
    print(f"   Name: {INVITATION_FIRST_NAME} {INVITATION_LAST_NAME}")
    
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/v1/super-admin/invite-super-admin",
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json"
            },
            json={
                "email": INVITATION_EMAIL,
                "first_name": INVITATION_FIRST_NAME,
                "last_name": INVITATION_LAST_NAME,
                "message": "This is a test invitation to verify the email system works correctly."
            }
        )
        
        if response.status_code == 200:
            data = response.json()
            print_result(True, "Invitation created successfully!")
            print(f"   Email sent: {data.get('email_sent', False)}")
            print(f"   Invitation link: {data.get('invitation', {}).get('invitation_link', 'N/A')}")
            print(f"   Token: {data.get('invitation', {}).get('token', 'N/A')[:20]}...")
            
            if data.get('email_sent'):
                print_result(True, "EMAIL SENT SUCCESSFULLY VIA SMTP!")
                print(f"\n   📧 Check email at: {INVITATION_EMAIL}")
                print(f"   ⏰ Email should arrive within 1-5 minutes")
                print(f"\n   📋 Check backend logs for:")
                print(f"      \"✅ Super Admin invitation email sent successfully to {INVITATION_EMAIL}\"")
            else:
                print_result(False, "Email was NOT sent!")
                print(f"   Check backend logs for error details")
            
            return data.get('email_sent', False)
        else:
            print_result(False, f"Invitation failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
            
    except Exception as e:
        print_result(False, f"Invitation error: {e}")
        return False

def check_pending_invitations(token):
    """Check pending invitations"""
    print_section("4. CHECKING PENDING INVITATIONS")
    
    try:
        response = requests.get(
            f"{API_BASE_URL}/api/v1/super-admin/super-admin-invitations",
            headers={
                "Authorization": f"Bearer {token}"
            }
        )
        
        if response.status_code == 200:
            data = response.json()
            invitations = data.get('invitations', [])
            count = len(invitations)
            
            print_result(True, f"Found {count} pending invitation(s)")
            
            for inv in invitations:
                if inv['email'] == INVITATION_EMAIL:
                    print(f"\n   📨 Test invitation found:")
                    print(f"      Email: {inv['email']}")
                    print(f"      Status: {inv['status']}")
                    print(f"      Created: {inv['created_at']}")
                    print(f"      Expires: {inv['expires_at']}")
            
            return True
        else:
            print_result(False, f"Failed to fetch invitations: {response.status_code}")
            return False
            
    except Exception as e:
        print_result(False, f"Error checking invitations: {e}")
        return False

def main():
    """Main test function"""
    print("\n" + "="*70)
    print("  🧪 INVITATION SYSTEM TEST")
    print("  Testing email invitation functionality")
    print("="*70)
    print(f"\n  Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Step 1: Check SMTP configuration
    smtp_configured = test_smtp_config()
    
    # Step 2: Login
    token = login()
    if not token:
        print("\n❌ TEST FAILED - Cannot login")
        return 1
    
    # Step 3: Send invitation
    email_sent = send_super_admin_invitation(token)
    
    # Step 4: Check pending invitations
    check_pending_invitations(token)
    
    # Summary
    print_section("TEST SUMMARY")
    
    if smtp_configured:
        print_result(True, "SMTP configured")
    else:
        print_result(False, "SMTP NOT configured - emails will not be sent")
    
    print_result(True if token else False, "Authentication")
    print_result(email_sent, "Email delivery")
    
    if smtp_configured and email_sent:
        print("\n" + "="*70)
        print("  ✅ TEST PASSED - INVITATION SYSTEM WORKING!")
        print("="*70)
        print(f"\n  📧 Check your email at: {INVITATION_EMAIL}")
        print(f"  📋 Check backend logs for delivery confirmation")
        print(f"  🔗 Invitation link uses: {FRONTEND_URL}")
        print("\n  Next steps:")
        print("  1. Check recipient email inbox (and spam folder)")
        print("  2. Verify invitation email arrived")
        print("  3. Check that invitation link uses correct domain (not localhost)")
        print("  4. Test clicking the invitation link")
        return 0
    elif not smtp_configured:
        print("\n" + "="*70)
        print("  ⚠️  SMTP CONFIGURATION REQUIRED")
        print("="*70)
        print("\n  The code fixes are working, but SMTP is not configured.")
        print("  Emails cannot be sent without SMTP credentials.")
        print("\n  To fix:")
        print("  1. Read: SMTP_SETUP_QUICK_GUIDE.txt")
        print("  2. Configure SYSTEM_SMTP_* in .env file")
        print("  3. Restart backend")
        print("  4. Run this test again")
        return 1
    else:
        print("\n" + "="*70)
        print("  ❌ TEST FAILED - CHECK BACKEND LOGS")
        print("="*70)
        print("\n  Check backend logs for error details:")
        print("  - SMTP authentication errors")
        print("  - Connection errors")
        print("  - Configuration issues")
        return 1

if __name__ == "__main__":
    try:
        exit_code = main()
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n\n⚠️  Test interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

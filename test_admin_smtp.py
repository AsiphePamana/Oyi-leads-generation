#!/usr/bin/env python3
"""
Test Super Admin SMTP Configuration
Verifies that saved SMTP settings work correctly
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from app.core.database import SessionLocal
from app.models.user import User, UserRole
from app.services.enhanced_email_service import EnhancedEmailService
from app.models.email_queue import EmailQueue
from datetime import datetime, timezone


def print_header(title):
    """Print formatted header"""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def test_admin_smtp_config():
    """Test 1: Check if admin SMTP is saved in database"""
    print_header("TEST 1: CHECKING ADMIN SMTP IN DATABASE")
    
    db = SessionLocal()
    try:
        # Find super admin
        admin = db.query(User).filter(
            User.role == UserRole.SUPER_ADMIN,
            User.is_active == True
        ).first()
        
        if not admin:
            print("❌ No Super Admin found in database")
            return False, None
        
        print(f"\n✅ Found Super Admin: {admin.email}")
        print(f"   Name: {admin.first_name} {admin.last_name}")
        print(f"   ID: {admin.id}")
        
        # Check SMTP configuration
        print("\n📧 SMTP Configuration:")
        print(f"   Host: {admin.smtp_host or '[NOT SET]'}")
        print(f"   Port: {admin.smtp_port or '[NOT SET]'}")
        print(f"   Username: {admin.smtp_username or '[NOT SET]'}")
        print(f"   Password: {'*' * len(admin.smtp_password) if admin.smtp_password else '[NOT SET]'}")
        print(f"   Use TLS: {admin.smtp_use_tls}")
        print(f"   Use SSL: {admin.smtp_use_ssl}")
        print(f"   From Name: {admin.email_from_name or '[NOT SET]'}")
        print(f"   From Address: {admin.email_from_address or '[NOT SET]'}")
        
        # Validate
        if not admin.smtp_host or not admin.smtp_username or not admin.smtp_password:
            print("\n❌ SMTP configuration INCOMPLETE!")
            print("\nRequired fields missing:")
            if not admin.smtp_host:
                print("  - SMTP Host")
            if not admin.smtp_username:
                print("  - SMTP Username")
            if not admin.smtp_password:
                print("  - SMTP Password")
            return False, None
        
        print("\n✅ SMTP configuration is COMPLETE")
        return True, admin
        
    finally:
        db.close()


def test_send_with_admin_smtp(admin, test_email):
    """Test 2: Send email using admin's SMTP"""
    print_header("TEST 2: SENDING EMAIL VIA ADMIN SMTP")
    
    print(f"\nAttempting to send test email...")
    print(f"From: {admin.first_name} <{admin.email_from_address or admin.email}>")
    print(f"To: {test_email}")
    print(f"SMTP: {admin.smtp_username}@{admin.smtp_host}:{admin.smtp_port}")
    
    try:
        success = EnhancedEmailService.send_with_user_smtp(
            user=admin,
            to_email=test_email,
            subject="[TEST] Super Admin SMTP Configuration Test",
            body=f"""Hello!

This is a test email to verify that Super Admin SMTP configuration is working correctly.

Admin Details:
- Name: {admin.first_name} {admin.last_name}
- Email: {admin.email}
- SMTP: {admin.smtp_host}

If you received this email, it means:
✅ Admin SMTP credentials are saved correctly
✅ Email service can retrieve admin settings
✅ Emails can be sent via admin's personal SMTP

Test Time: {datetime.now(timezone.utc).isoformat()}

Best regards,
Oyi Drive System Test
""",
            html_body=f"""
<html>
<body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
    <h2 style="color: #667eea;">✅ SMTP Test Successful!</h2>
    
    <p>This is a test email to verify that Super Admin SMTP configuration is working correctly.</p>
    
    <div style="background-color: #f0f4f8; padding: 15px; border-radius: 5px; margin: 20px 0;">
        <h3 style="margin-top: 0;">Admin Details:</h3>
        <ul>
            <li><strong>Name:</strong> {admin.first_name} {admin.last_name}</li>
            <li><strong>Email:</strong> {admin.email}</li>
            <li><strong>SMTP Host:</strong> {admin.smtp_host}</li>
        </ul>
    </div>
    
    <p><strong>If you received this email, it means:</strong></p>
    <ul>
        <li>✅ Admin SMTP credentials are saved correctly</li>
        <li>✅ Email service can retrieve admin settings</li>
        <li>✅ Emails can be sent via admin's personal SMTP</li>
    </ul>
    
    <p style="color: #666; font-size: 12px; margin-top: 30px;">
        Test Time: {datetime.now(timezone.utc).isoformat()}<br>
        Oyi Drive System Test
    </p>
</body>
</html>
"""
        )
        
        if success:
            print("\n✅ EMAIL SENT SUCCESSFULLY!")
            print(f"\n📬 Check inbox: {test_email}")
            print(f"   Expected From: {admin.email_from_name or admin.first_name} <{admin.email_from_address or admin.email}>")
            return True
        else:
            print("\n❌ EMAIL SENDING FAILED!")
            print("   Check backend logs for detailed error")
            return False
            
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_email_queue_with_admin(admin, test_email):
    """Test 3: Queue email with admin SMTP"""
    print_header("TEST 3: EMAIL QUEUE WITH ADMIN SMTP")
    
    db = SessionLocal()
    try:
        print(f"\nQueuing test email...")
        print(f"Admin ID: {admin.id}")
        print(f"Recipient: {test_email}")
        
        # Queue email
        queued = EnhancedEmailService.queue_email(
            db=db,
            to_email=test_email,
            subject="[TEST] Queued Email via Admin SMTP",
            body=f"""This email was queued and should be sent via {admin.first_name}'s SMTP.

Admin: {admin.email}
SMTP: {admin.smtp_host}

Test Time: {datetime.now(timezone.utc).isoformat()}
""",
            smtp_user_id=admin.id,
            priority=1
        )
        
        print(f"\n✅ Email queued successfully!")
        print(f"   Queue ID: {queued.id}")
        print(f"   Status: {queued.status}")
        print(f"   SMTP User ID: {queued.smtp_user_id}")
        print(f"   Scheduled For: {queued.scheduled_for}")
        
        # Process queue
        print("\n📨 Processing email queue...")
        stats = EnhancedEmailService.process_email_queue(db, max_emails=1)
        
        print(f"\n📊 Queue Processing Results:")
        print(f"   Processed: {stats['processed']}")
        print(f"   Sent: {stats['sent']}")
        print(f"   Failed: {stats['failed']}")
        
        # Check email status
        db.refresh(queued)
        print(f"\n📧 Email Status After Processing:")
        print(f"   Status: {queued.status}")
        print(f"   Attempts: {queued.attempts}")
        print(f"   Sent At: {queued.sent_at or 'Not sent'}")
        if queued.last_error:
            print(f"   Last Error: {queued.last_error}")
        
        if queued.status == "sent":
            print("\n✅ QUEUE TEST PASSED!")
            print(f"📬 Check inbox: {test_email}")
            return True
        else:
            print("\n❌ QUEUE TEST FAILED!")
            print(f"   Email status: {queued.status}")
            return False
        
    finally:
        db.close()


def test_approval_workflow_simulation(admin, test_email):
    """Test 4: Simulate approval email workflow"""
    print_header("TEST 4: APPROVAL WORKFLOW SIMULATION")
    
    db = SessionLocal()
    try:
        print(f"\nSimulating package approval email...")
        print(f"Approver: {admin.first_name} {admin.last_name}")
        print(f"User Email: {test_email}")
        
        # This mimics what happens in PackageRequestWorkflowService._send_approval_email()
        subject = "Your Premium Package request is approved! 🎉"
        body = f"""Hello Test User,

Your request for Premium Package has been approved by {admin.first_name}.

This email is sent via {admin.first_name}'s personal SMTP:
- SMTP Host: {admin.smtp_host}
- From: {admin.email_from_name or admin.first_name} <{admin.email_from_address or admin.email}>

Best regards,
{admin.first_name}
"""
        
        queued = EnhancedEmailService.queue_email(
            db=db,
            to_email=test_email,
            subject=subject,
            body=body,
            smtp_user_id=admin.id,  # Uses approver's SMTP
            priority=1
        )
        
        print(f"✅ Approval email queued (ID: {queued.id})")
        
        # Process queue
        print("\n📨 Processing approval email...")
        stats = EnhancedEmailService.process_email_queue(db, max_emails=1)
        
        # Check status
        db.refresh(queued)
        
        if queued.status == "sent":
            print("\n✅ APPROVAL WORKFLOW TEST PASSED!")
            print(f"\n📬 Check inbox: {test_email}")
            print(f"   Expected From: {admin.email_from_name or admin.first_name} <{admin.email_from_address or admin.email}>")
            print(f"   Subject: {subject}")
            return True
        else:
            print(f"\n❌ APPROVAL WORKFLOW TEST FAILED!")
            print(f"   Status: {queued.status}")
            if queued.last_error:
                print(f"   Error: {queued.last_error}")
            return False
        
    finally:
        db.close()


def main():
    """Main test function"""
    print_header("SUPER ADMIN SMTP CONFIGURATION TEST")
    print("\nThis script will test if the saved super admin SMTP settings work correctly.")
    
    # Test 1: Check database
    config_ok, admin = test_admin_smtp_config()
    if not config_ok:
        print("\n" + "=" * 70)
        print("  ❌ TEST ABORTED - SMTP NOT CONFIGURED")
        print("=" * 70)
        print("\nPlease configure SMTP in Settings > Email Configuration")
        sys.exit(1)
    
    # Get test email
    print("\n" + "-" * 70)
    test_email = input("\nEnter email address to receive test emails: ").strip()
    
    if not test_email or '@' not in test_email:
        print("❌ Invalid email address")
        sys.exit(1)
    
    print(f"\nTest emails will be sent to: {test_email}")
    print(f"From admin: {admin.first_name} <{admin.email_from_address or admin.email}>")
    input("\nPress Enter to continue...")
    
    # Run tests
    results = {}
    
    # Test 2: Direct send
    results['direct_send'] = test_send_with_admin_smtp(admin, test_email)
    input("\nPress Enter to continue to next test...")
    
    # Test 3: Queue send
    results['queue_send'] = test_email_queue_with_admin(admin, test_email)
    input("\nPress Enter to continue to next test...")
    
    # Test 4: Approval workflow
    results['approval_workflow'] = test_approval_workflow_simulation(admin, test_email)
    
    # Summary
    print_header("TEST SUMMARY")
    
    passed = sum(results.values())
    total = len(results)
    
    print(f"\nTests Passed: {passed}/{total}")
    print("\nDetailed Results:")
    print(f"  1. Database SMTP Config:     {'✅ PASS' if config_ok else '❌ FAIL'}")
    print(f"  2. Direct Email Send:        {'✅ PASS' if results.get('direct_send') else '❌ FAIL'}")
    print(f"  3. Queue Email Send:         {'✅ PASS' if results.get('queue_send') else '❌ FAIL'}")
    print(f"  4. Approval Workflow:        {'✅ PASS' if results.get('approval_workflow') else '❌ FAIL'}")
    
    if passed == total:
        print("\n🎉 ALL TESTS PASSED!")
        print("\nSuper Admin SMTP is configured correctly!")
        print("\nWhat this means:")
        print("  ✅ Admin's SMTP credentials are saved in database")
        print("  ✅ Email service can retrieve and use admin's SMTP")
        print("  ✅ When admin approves a request, email will be sent from their account")
        print("  ✅ Users will receive emails FROM the admin's personal email")
        
        print(f"\n📬 Check your inbox: {test_email}")
        print(f"   You should have received {total} test emails")
        print(f"   All from: {admin.email_from_name or admin.first_name} <{admin.email_from_address or admin.email}>")
        
    else:
        print("\n⚠️  SOME TESTS FAILED")
        print("\nTroubleshooting:")
        if not results.get('direct_send'):
            print("  1. Check SMTP credentials in database")
            print("  2. Verify SMTP server address and port")
            print("  3. Check if SMTP username/password are correct")
        if not results.get('queue_send'):
            print("  4. Email queue processing may have issues")
            print("  5. Check backend logs for detailed errors")
        if not results.get('approval_workflow'):
            print("  6. Workflow integration needs attention")
    
    print("\n" + "=" * 70)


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

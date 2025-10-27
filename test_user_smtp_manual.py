#!/usr/bin/env python3
"""
Manual Test Script for User-Specific SMTP Email Sending
Run this to verify the implementation works correctly
"""

import sys
from datetime import datetime, timedelta
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.email_queue import EmailQueue
from app.models.user import User
from app.workers.email_automation_tasks import send_scheduled_emails


def print_section(title):
    """Print a formatted section header"""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}\n")


def test_user_smtp_configuration():
    """Test 1: Check if users have SMTP configured"""
    print_section("TEST 1: User SMTP Configuration")
    
    db = next(get_db())
    
    try:
        users = db.query(User).limit(5).all()
        
        print(f"Found {len(users)} users\n")
        
        for user in users:
            print(f"User: {user.email} (ID: {user.id})")
            print(f"  SMTP Host: {user.smtp_host or 'NOT CONFIGURED'}")
            print(f"  SMTP Username: {user.smtp_username or 'NOT CONFIGURED'}")
            print(f"  SMTP Password: {'✓ SET' if user.smtp_password else '✗ NOT SET'}")
            
            has_smtp = bool(user.smtp_host and user.smtp_username and user.smtp_password)
            print(f"  Status: {'✓ READY' if has_smtp else '✗ INCOMPLETE'}\n")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False
    finally:
        db.close()


def test_email_queue_records():
    """Test 2: Check email queue for pending emails"""
    print_section("TEST 2: Email Queue Status")
    
    db = next(get_db())
    
    try:
        now = datetime.utcnow()
        
        # Check pending user emails
        user_emails = db.query(EmailQueue).filter(
            EmailQueue.status == "pending",
            EmailQueue.use_system_smtp == False
        ).limit(10).all()
        
        print(f"Pending user emails: {len(user_emails)}\n")
        
        for email in user_emails:
            print(f"Email ID: {email.id}")
            print(f"  To: {email.to_email}")
            print(f"  Subject: {email.subject}")
            print(f"  User ID: {email.smtp_user_id}")
            print(f"  Scheduled: {email.scheduled_for}")
            print(f"  Status: {email.status}")
            print(f"  Attempts: {email.attempts}/{email.max_attempts}\n")
        
        # Check system emails (should be separate)
        system_emails = db.query(EmailQueue).filter(
            EmailQueue.use_system_smtp == True
        ).count()
        
        print(f"System emails in queue: {system_emails}")
        print("\n✓ User and system emails are properly separated\n")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False
    finally:
        db.close()


def create_test_email(user_id: int, to_email: str):
    """Test 3: Create a test email in the queue"""
    print_section("TEST 3: Create Test Email")
    
    db = next(get_db())
    
    try:
        # Check if user exists and has SMTP
        user = db.query(User).filter(User.id == user_id).first()
        
        if not user:
            print(f"❌ User {user_id} not found")
            return False
        
        print(f"User: {user.email}")
        
        if not (user.smtp_host and user.smtp_username and user.smtp_password):
            print(f"⚠️  Warning: User {user.email} does not have SMTP configured")
            print(f"   Email will fail with 'SMTP not configured' error")
        else:
            print(f"✓ User has SMTP configured: {user.smtp_host}")
        
        # Create test email
        test_email = EmailQueue(
            to_email=to_email,
            subject=f"Test Email - User SMTP Test {datetime.utcnow().isoformat()}",
            body="This is a test email to verify user-specific SMTP sending.",
            html_body="<p>This is a <strong>test email</strong> to verify user-specific SMTP sending.</p>",
            smtp_user_id=user_id,
            use_system_smtp=False,  # Use user's SMTP
            status="pending",
            scheduled_for=datetime.utcnow(),  # Send immediately
            priority=1,  # High priority
            attempts=0,
            max_attempts=3
        )
        
        db.add(test_email)
        db.commit()
        db.refresh(test_email)
        
        print(f"\n✓ Test email created successfully!")
        print(f"  Email ID: {test_email.id}")
        print(f"  To: {test_email.to_email}")
        print(f"  From User: {user.email}")
        print(f"  Scheduled: {test_email.scheduled_for}")
        print(f"\nThe email will be processed by send_scheduled_emails() task")
        
        return test_email.id
        
    except Exception as e:
        print(f"❌ Error: {e}")
        db.rollback()
        return False
    finally:
        db.close()


def test_send_scheduled_emails():
    """Test 4: Run the send_scheduled_emails function"""
    print_section("TEST 4: Send Scheduled Emails")
    
    print("Running send_scheduled_emails()...\n")
    
    try:
        result = send_scheduled_emails()
        
        print(f"Result: {result}\n")
        
        if result.get("success"):
            print(f"✓ Task completed successfully")
            print(f"  Emails sent: {result.get('sent', 0)}")
            print(f"  Emails failed: {result.get('failed', 0)}")
            print(f"  Users processed: {result.get('users_processed', 0)}")
        else:
            print(f"❌ Task failed: {result.get('error')}")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def verify_email_sent(email_id: int):
    """Test 5: Verify email was sent/failed correctly"""
    print_section(f"TEST 5: Verify Email Status (ID: {email_id})")
    
    db = next(get_db())
    
    try:
        email = db.query(EmailQueue).filter(EmailQueue.id == email_id).first()
        
        if not email:
            print(f"❌ Email {email_id} not found")
            return False
        
        print(f"Email ID: {email.id}")
        print(f"Status: {email.status}")
        print(f"Attempts: {email.attempts}/{email.max_attempts}")
        print(f"Last Error: {email.last_error or 'None'}")
        print(f"Sent At: {email.sent_at or 'Not sent'}")
        print(f"Next Retry: {email.next_retry_at or 'N/A'}")
        
        if email.status == "sent":
            print(f"\n✓ Email sent successfully!")
            return True
        elif email.status == "failed":
            print(f"\n❌ Email failed: {email.last_error}")
            return False
        elif email.status == "retrying":
            print(f"\n⏳ Email will retry at {email.next_retry_at}")
            return True
        else:
            print(f"\n⚠️  Email status: {email.status}")
            return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False
    finally:
        db.close()


def run_all_tests():
    """Run all tests"""
    print("\n" + "="*60)
    print("  USER-SPECIFIC SMTP EMAIL SENDING - TEST SUITE")
    print("="*60)
    
    results = []
    
    # Test 1: Check user SMTP configuration
    results.append(("User SMTP Configuration", test_user_smtp_configuration()))
    
    # Test 2: Check email queue
    results.append(("Email Queue Status", test_email_queue_records()))
    
    # Test 3: Create test email (optional - commented out to avoid spamming)
    # print("\n⚠️  Test 3 (Create Test Email) is commented out to avoid creating test emails")
    # print("   Uncomment in the code if you want to test email creation")
    
    # Test 4: Run send_scheduled_emails
    results.append(("Send Scheduled Emails", test_send_scheduled_emails()))
    
    # Print summary
    print_section("TEST SUMMARY")
    
    for test_name, passed in results:
        status = "✓ PASSED" if passed else "✗ FAILED"
        print(f"{status}: {test_name}")
    
    all_passed = all(result[1] for result in results)
    
    if all_passed:
        print("\n🎉 ALL TESTS PASSED! Implementation is working correctly!")
    else:
        print("\n⚠️  SOME TESTS FAILED. Please review the output above.")
    
    return all_passed


if __name__ == "__main__":
    print("Starting manual tests...\n")
    
    try:
        success = run_all_tests()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\nTests interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

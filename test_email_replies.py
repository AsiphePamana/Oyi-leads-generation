#!/usr/bin/env python3
"""
Test script for email reply detection and AI auto-response
"""

import sys
import os

# Add the project directory to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.services.imap_service import imap_service
from app.workers.email_automation_tasks import poll_email_responses

def test_imap_connection():
    """Test if IMAP is configured and can connect"""
    print("=" * 60)
    print("TESTING IMAP CONNECTION")
    print("=" * 60)
    
    if imap_service.is_available():
        print("✅ IMAP is configured and available")
        print(f"   Host: {imap_service.host}")
        print(f"   Port: {imap_service.port}")
        print(f"   Username: {imap_service.username}")
        print(f"   SSL: {imap_service.use_ssl}")
        
        try:
            print("\n📧 Fetching unread emails...")
            emails = imap_service.fetch_unread_emails(limit=5)
            print(f"✅ Found {len(emails)} unread emails")
            
            if emails:
                print("\nFirst email preview:")
                email = emails[0]
                print(f"   From: {email.get('from_email', 'Unknown')}")
                print(f"   Subject: {email.get('subject', 'No subject')[:50]}...")
                print(f"   Is Reply: {email.get('is_reply', False)}")
        except Exception as e:
            print(f"❌ Error fetching emails: {e}")
            return False
    else:
        print("❌ IMAP is NOT configured")
        print("\nRequired .env variables:")
        print("   IMAP_HOST")
        print("   IMAP_PORT")
        print("   IMAP_USERNAME")
        print("   IMAP_PASSWORD")
        print("\nPlease add these to your .env file")
        return False
    
    return True

def test_manual_poll():
    """Manually trigger the email polling task"""
    print("\n" + "=" * 60)
    print("MANUALLY TRIGGERING EMAIL POLL")
    print("=" * 60)
    
    try:
        print("📨 Queuing poll_email_responses task...")
        result = poll_email_responses.delay()
        print(f"✅ Task queued with ID: {result.id}")
        print("\nWaiting for result (timeout: 30 seconds)...")
        
        task_result = result.get(timeout=30)
        print(f"\n✅ Task completed!")
        print(f"   Result: {task_result}")
        
        if task_result.get('success'):
            processed = task_result.get('processed', 0)
            matched = task_result.get('matched', 0)
            print(f"\n📊 Statistics:")
            print(f"   Processed: {processed} emails")
            print(f"   Matched: {matched} replies to campaigns")
        else:
            error = task_result.get('error', 'Unknown error')
            print(f"\n❌ Task failed: {error}")
            
    except Exception as e:
        print(f"❌ Error triggering task: {e}")
        return False
    
    return True

def main():
    """Run all tests"""
    print("\n🧪 EMAIL REPLY DETECTION TEST SUITE\n")
    
    # Test 1: IMAP Connection
    imap_ok = test_imap_connection()
    
    if not imap_ok:
        print("\n⚠️  IMAP is not configured. Email polling will not work.")
        print("Please follow the instructions in EMAIL_REPLY_SETUP.md")
        return
    
    # Test 2: Manual Poll
    print("\n")
    poll_ok = test_manual_poll()
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    print(f"IMAP Connection: {'✅ PASS' if imap_ok else '❌ FAIL'}")
    print(f"Manual Poll: {'✅ PASS' if poll_ok else '❌ FAIL'}")
    
    if imap_ok and poll_ok:
        print("\n🎉 All tests passed! Email reply detection is working.")
        print("\nNext steps:")
        print("1. Send a test campaign email")
        print("2. Reply to it from the recipient's email")
        print("3. Wait 15 minutes for automatic polling")
        print("4. Or run this script again to manually trigger polling")
    else:
        print("\n⚠️  Some tests failed. Please check the errors above.")

if __name__ == "__main__":
    main()

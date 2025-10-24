#!/usr/bin/env python3
"""
Retry Failed Emails
Reset retrying emails back to pending and process them
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from app.core.database import SessionLocal
from app.models.email_queue import EmailQueue
from app.services.enhanced_email_service import EnhancedEmailService


def main():
    print("=" * 70)
    print("  RETRYING FAILED EMAILS")
    print("=" * 70)
    
    db = SessionLocal()
    
    try:
        # Get retrying emails
        retrying_emails = db.query(EmailQueue).filter(
            EmailQueue.status == 'retrying'
        ).all()
        
        if not retrying_emails:
            print("\n✅ No emails to retry!")
            return
        
        print(f"\n📧 Found {len(retrying_emails)} emails to retry:\n")
        
        for email in retrying_emails:
            print(f"  - {email.to_email}: {email.subject}")
            # Reset to pending
            email.status = 'pending'
            email.attempts = 0
            email.last_error = None
        
        db.commit()
        print(f"\n✅ Reset {len(retrying_emails)} emails to pending status")
        
        # Now process them
        print("\n📨 Processing email queue...")
        stats = EnhancedEmailService.process_email_queue(db, max_emails=100)
        
        print("\n" + "=" * 70)
        print("  RESULTS")
        print("=" * 70)
        
        print(f"\n📊 Email Processing Summary:")
        print(f"  Processed: {stats['processed']}")
        print(f"  Sent: {stats['sent']}")
        print(f"  Failed: {stats['failed']}")
        
        if stats['sent'] > 0:
            print(f"\n✅ {stats['sent']} emails sent successfully!")
        
        if stats['failed'] > 0:
            print(f"\n❌ {stats['failed']} emails still failed")
            print("   Check backend logs for details")
        
        print("\n" + "=" * 70)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    
    finally:
        db.close()


if __name__ == "__main__":
    main()

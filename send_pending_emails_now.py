#!/usr/bin/env python3
"""
Send Pending Emails NOW
Manually process the email queue to send all pending emails immediately
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from app.core.database import SessionLocal
from app.services.enhanced_email_service import EnhancedEmailService


def main():
    print("=" * 70)
    print("  SENDING PENDING EMAILS")
    print("=" * 70)
    
    db = SessionLocal()
    
    try:
        print("\n📧 Processing email queue...")
        
        # Process all pending emails (up to 100)
        stats = EnhancedEmailService.process_email_queue(db, max_emails=100)
        
        print("\n" + "=" * 70)
        print("  RESULTS")
        print("=" * 70)
        
        print(f"\n📊 Email Processing Summary:")
        print(f"  Processed: {stats['processed']}")
        print(f"  Sent: {stats['sent']}")
        print(f"  Failed: {stats['failed']}")
        print(f"  Skipped: {stats['skipped']}")
        
        if stats['sent'] > 0:
            print(f"\n✅ {stats['sent']} emails sent successfully!")
            print("\n📬 Check the following inboxes:")
            print("  - User acknowledgment emails (from admin@sics.co.za)")
            print("  - Admin notification emails (from asiphe.pamana@sics.co.za)")
        
        if stats['failed'] > 0:
            print(f"\n❌ {stats['failed']} emails failed to send")
            print("   Check backend logs for details")
        
        print("\n" + "=" * 70)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        db.close()


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Fix enum case sensitivity issues in database
PostgreSQL enums are case-sensitive, need to ensure consistency
"""

from sqlalchemy import text
from app.core.database import SessionLocal

def fix_enum_values():
    db = SessionLocal()
    
    try:
        print("=" * 80)
        print("FIXING ENUM CASE SENSITIVITY")
        print("=" * 80)
        print()
        
        # Fix email_outreach_status enum values
        print("Fixing email_outreach_status enum values...")
        
        # Update lowercase to uppercase
        result = db.execute(text("""
            UPDATE leads 
            SET email_outreach_status = UPPER(email_outreach_status)::emailoutreachstatus
            WHERE email_outreach_status::text IN ('new', 'pending', 'sent', 'opened', 'clicked', 'replied', 'bounced', 'unsubscribed', 'failed')
        """))
        
        db.commit()
        print(f"✅ Updated {result.rowcount} leads")
        
        # Verify
        result = db.execute(text("""
            SELECT email_outreach_status, COUNT(*) 
            FROM leads 
            GROUP BY email_outreach_status
        """))
        
        print("\nCurrent email_outreach_status distribution:")
        for row in result:
            print(f"  {row[0]}: {row[1]} leads")
        
        print("\n✅ Enum fix complete!")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error: {str(e)}")
        print("\nThis might be because the enum values are already correct.")
        print("Or the enum type needs to be recreated.")
    finally:
        db.close()

if __name__ == "__main__":
    fix_enum_values()

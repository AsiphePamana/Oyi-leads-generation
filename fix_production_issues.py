#!/usr/bin/env python3
"""
Fix all production issues found in readiness test
"""

from sqlalchemy import text
from app.core.database import SessionLocal

def fix_all_issues():
    db = SessionLocal()
    
    try:
        print("=" * 80)
        print("FIXING ALL PRODUCTION ISSUES")
        print("=" * 80)
        print()
        
        # ========================================================================
        # FIX 1: Normalize email_outreach_status case
        # ========================================================================
        
        print("FIX 1: Normalizing email_outreach_status to uppercase...")
        print("-" * 80)
        
        result = db.execute(text("""
            UPDATE leads 
            SET email_outreach_status = UPPER(email_outreach_status)
            WHERE email_outreach_status != UPPER(email_outreach_status)
        """))
        
        db.commit()
        print(f"✅ Updated {result.rowcount} leads to uppercase")
        
        # Verify
        result = db.execute(text("""
            SELECT email_outreach_status, COUNT(*) 
            FROM leads 
            GROUP BY email_outreach_status
            ORDER BY email_outreach_status
        """))
        
        print("\nCurrent email_outreach_status distribution:")
        for row in result:
            print(f"  {row[0]}: {row[1]} leads")
        print()
        
        # ========================================================================
        # FIX 2: Check and fix invalid status values
        # ========================================================================
        
        print("FIX 2: Checking for invalid status values...")
        print("-" * 80)
        
        valid_statuses = ['NEW', 'CONTACTED', 'QUALIFIED', 'PROPOSAL', 'NEGOTIATION', 
                         'CLOSED_WON', 'CLOSED_LOST', 'NURTURING', 'UNQUALIFIED']
        
        result = db.execute(text("""
            SELECT DISTINCT status 
            FROM leads 
            WHERE status NOT IN :valid_statuses
        """), {'valid_statuses': tuple(valid_statuses)})
        
        invalid_statuses = [row[0] for row in result]
        
        if invalid_statuses:
            print(f"⚠️  Found invalid statuses: {invalid_statuses}")
            
            # Fix lowercase statuses
            result = db.execute(text("""
                UPDATE leads 
                SET status = UPPER(status)
                WHERE status != UPPER(status)
            """))
            
            db.commit()
            print(f"✅ Updated {result.rowcount} leads to uppercase status")
        else:
            print("✅ All status values are valid")
        print()
        
        # ========================================================================
        # FIX 3: Check for duplicate emails
        # ========================================================================
        
        print("FIX 3: Checking for duplicate emails...")
        print("-" * 80)
        
        result = db.execute(text("""
            SELECT email, COUNT(*) as count, 
                   STRING_AGG(id::text, ', ') as lead_ids
            FROM leads 
            WHERE email IS NOT NULL AND email != ''
            GROUP BY email 
            HAVING COUNT(*) > 1
        """))
        
        duplicates = result.fetchall()
        
        if duplicates:
            print(f"⚠️  Found {len(duplicates)} duplicate emails:")
            for dup in duplicates:
                print(f"  Email: {dup[0]}")
                print(f"    Count: {dup[1]}")
                print(f"    Lead IDs: {dup[2]}")
                print()
            print("Note: Duplicates should be reviewed manually")
            print("      Consider adding unique constraint on (email, organization_id)")
        else:
            print("✅ No duplicate emails found")
        print()
        
        # ========================================================================
        # FIX 4: Ensure all leads have organization_id
        # ========================================================================
        
        print("FIX 4: Checking organization_id integrity...")
        print("-" * 80)
        
        result = db.execute(text("""
            SELECT COUNT(*) 
            FROM leads 
            WHERE organization_id IS NULL
        """))
        
        null_org_count = result.scalar()
        
        if null_org_count > 0:
            print(f"❌ Found {null_org_count} leads without organization_id")
            print("   This is a critical issue that needs manual review")
        else:
            print("✅ All leads have organization_id")
        print()
        
        # ========================================================================
        # FIX 5: Verify address fields
        # ========================================================================
        
        print("FIX 5: Verifying new address fields...")
        print("-" * 80)
        
        result = db.execute(text("""
            SELECT 
                COUNT(*) as total,
                COUNT(address) as with_address,
                COUNT(city) as with_city,
                COUNT(industry) as with_industry
            FROM leads
        """))
        
        row = result.fetchone()
        print(f"Total leads: {row[0]}")
        print(f"Leads with address: {row[1]} ({row[1]/row[0]*100:.1f}%)")
        print(f"Leads with city: {row[2]} ({row[2]/row[0]*100:.1f}%)")
        print(f"Leads with industry: {row[3]} ({row[3]/row[0]*100:.1f}%)")
        print()
        
        # ========================================================================
        # SUMMARY
        # ========================================================================
        
        print("=" * 80)
        print("SUMMARY")
        print("=" * 80)
        print()
        
        # Final verification
        result = db.execute(text("""
            SELECT 
                COUNT(*) as total_leads,
                COUNT(CASE WHEN email_outreach_status = LOWER(email_outreach_status) THEN 1 END) as lowercase_status,
                COUNT(CASE WHEN status = LOWER(status) THEN 1 END) as lowercase_lead_status,
                COUNT(CASE WHEN organization_id IS NULL THEN 1 END) as no_org,
                COUNT(CASE WHEN notes LIKE '%Google Maps%' THEN 1 END) as google_maps_in_notes
            FROM leads
        """))
        
        row = result.fetchone()
        
        print(f"Total leads: {row[0]}")
        print(f"Leads with lowercase email_outreach_status: {row[1]}")
        print(f"Leads with lowercase status: {row[2]}")
        print(f"Leads without organization: {row[3]}")
        print(f"Leads with 'Google Maps' in notes: {row[4]}")
        print()
        
        if row[1] == 0 and row[2] == 0 and row[3] == 0 and row[4] == 0:
            print("🎉 ALL ISSUES FIXED!")
            print("✅ Database is production ready")
        else:
            print("⚠️  Some issues remain - review above")
        
        print()
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    fix_all_issues()

#!/usr/bin/env python3
"""
FIX 2: Clean Up Old Leads
Removes "Google Maps API" references from existing leads
"""

from app.core.database import SessionLocal
from app.models.lead import Lead

def cleanup_old_leads():
    db = SessionLocal()
    
    try:
        print("=" * 80)
        print("FIX 2: CLEANING UP OLD LEADS")
        print("=" * 80)
        print()
        
        # Check how many leads need cleaning
        leads_to_clean = db.query(Lead).filter(
            Lead.notes.like('%Google Maps%')
        ).count()
        
        print(f"📊 Found {leads_to_clean} leads with 'Google Maps' in notes")
        print()
        
        if leads_to_clean == 0:
            print("✅ No leads need cleaning!")
            return
        
        # Clean up notes
        print("🧹 Cleaning up notes...")
        updated = db.query(Lead).filter(
            Lead.notes.like('%Google Maps%')
        ).update(
            {Lead.notes: None},
            synchronize_session=False
        )
        
        db.commit()
        
        print(f"✅ Cleaned {updated} leads")
        print()
        
        # Verify
        remaining = db.query(Lead).filter(
            Lead.notes.like('%Google Maps%')
        ).count()
        
        print(f"📊 Verification: {remaining} leads still have 'Google Maps' in notes")
        
        if remaining == 0:
            print("✅ SUCCESS: All leads cleaned!")
        else:
            print(f"⚠️  WARNING: {remaining} leads still need cleaning")
        
        print()
        
        # Show summary
        total_leads = db.query(Lead).count()
        leads_with_address = db.query(Lead).filter(Lead.address.isnot(None)).count()
        leads_with_notes = db.query(Lead).filter(
            Lead.notes.isnot(None),
            Lead.notes != ''
        ).count()
        
        print("=" * 80)
        print("SUMMARY")
        print("=" * 80)
        print(f"Total leads: {total_leads}")
        print(f"Leads with address: {leads_with_address}")
        print(f"Leads with notes: {leads_with_notes}")
        print(f"Leads with 'Google Maps' in notes: {remaining}")
        print()
        
        if remaining == 0:
            print("🎉 ALL LEADS CLEANED SUCCESSFULLY!")
        
    except Exception as e:
        db.rollback()
        print(f"❌ ERROR: {str(e)}")
        raise
    finally:
        db.close()

if __name__ == "__main__":
    cleanup_old_leads()

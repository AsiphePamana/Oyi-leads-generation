#!/usr/bin/env python3
"""
Migration script to add address, city, and industry fields to the leads table.
This fixes the 'Lead' object has no attribute 'address' error.
"""

import sys
import os
from sqlalchemy import text
from app.core.database import SessionLocal, engine

def add_lead_fields():
    """Add missing fields to leads table"""
    
    print("🔄 Adding missing fields to leads table...")
    
    # SQL commands to add the new columns
    migrations = [
        "ALTER TABLE leads ADD COLUMN IF NOT EXISTS address TEXT;",
        "ALTER TABLE leads ADD COLUMN IF NOT EXISTS city VARCHAR(100);", 
        "ALTER TABLE leads ADD COLUMN IF NOT EXISTS industry VARCHAR(200);"
    ]
    
    try:
        db = SessionLocal()
        
        for migration in migrations:
            print(f"   Executing: {migration}")
            db.execute(text(migration))
        
        db.commit()
        print("✅ Successfully added missing fields to leads table")
        
        # Verify the columns exist
        result = db.execute(text("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name = 'leads' 
            AND column_name IN ('address', 'city', 'industry')
            ORDER BY column_name;
        """))
        
        columns = [row[0] for row in result.fetchall()]
        print(f"✅ Verified columns exist: {columns}")
        
        db.close()
        return True
        
    except Exception as e:
        print(f"❌ Error adding fields: {e}")
        if 'db' in locals():
            db.rollback()
            db.close()
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("  LEAD FIELDS MIGRATION")
    print("=" * 60)
    
    success = add_lead_fields()
    
    if success:
        print("\n🎉 Migration completed successfully!")
        print("   The 'Lead' object has no attribute 'address' error should now be fixed.")
        print("\n⚠️  Please restart your backend server for changes to take effect:")
        print("   ./start-all.sh")
    else:
        print("\n❌ Migration failed!")
        sys.exit(1)

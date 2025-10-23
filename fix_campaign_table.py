#!/usr/bin/env python3
"""Fix campaigns table by adding back the status column"""

from app.core.database import engine
from sqlalchemy import text

def fix_campaign_table():
    """Add status column back to campaigns table"""
    
    with engine.connect() as conn:
        # Start transaction
        trans = conn.begin()
        
        try:
            print("🔧 Fixing campaigns table...")
            
            # Check if status column exists
            result = conn.execute(text("""
                SELECT column_name 
                FROM information_schema.columns 
                WHERE table_name = 'campaigns' AND column_name = 'status'
            """))
            
            has_status = result.fetchone() is not None
            
            if not has_status:
                print("\n⚠️  Status column missing - adding it back...")
                
                # Add status column
                conn.execute(text("""
                    ALTER TABLE campaigns 
                    ADD COLUMN status campaignstatus DEFAULT 'draft' NOT NULL
                """))
                
                print("✅ Status column added back to campaigns table")
            else:
                print("✅ Status column already exists")
            
            # Verify columns
            result = conn.execute(text("""
                SELECT column_name, data_type, column_default
                FROM information_schema.columns 
                WHERE table_name = 'campaigns' 
                ORDER BY ordinal_position
            """))
            
            print("\n📋 Campaigns table columns:")
            for row in result:
                print(f"   - {row[0]}: {row[1]} (default: {row[2]})")
            
            trans.commit()
            print("\n🎉 Campaigns table fixed successfully!")
            
        except Exception as e:
            trans.rollback()
            print(f"\n❌ Error: {e}")
            import traceback
            traceback.print_exc()
            raise

if __name__ == "__main__":
    fix_campaign_table()

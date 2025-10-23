#!/usr/bin/env python3
"""Fix campaigntype enum to use lowercase values"""

from app.core.database import engine
from sqlalchemy import text

def fix_campaigntype_enum():
    """Fix campaigntype enum to match Python enum values"""
    
    with engine.connect() as conn:
        trans = conn.begin()
        
        try:
            print("🔧 Fixing campaigntype enum...")
            
            # Check current values
            result = conn.execute(text("""
                SELECT enumlabel 
                FROM pg_enum 
                WHERE enumtypid = (SELECT oid FROM pg_type WHERE typname = 'campaigntype')
                ORDER BY enumsortorder
            """))
            
            current_values = [row[0] for row in result]
            print(f"\n📋 Current enum values: {current_values}")
            
            if 'ONE_TIME' in current_values:
                print("\n⚠️  Found uppercase values - converting to lowercase...")
                
                # Drop and recreate enum with lowercase values
                conn.execute(text("DROP TYPE IF EXISTS campaigntype CASCADE"))
                conn.execute(text("""
                    CREATE TYPE campaigntype AS ENUM (
                        'one_time', 
                        'sequence', 
                        'drip', 
                        'follow_up'
                    )
                """))
                
                print("✅ Enum recreated with lowercase values")
                
                # Add column back to campaigns table
                conn.execute(text("""
                    ALTER TABLE campaigns 
                    ADD COLUMN campaign_type campaigntype DEFAULT 'one_time' NOT NULL
                """))
                
                print("✅ campaign_type column added back")
            else:
                print("✅ Enum already has lowercase values")
            
            # Verify
            result = conn.execute(text("""
                SELECT enumlabel 
                FROM pg_enum 
                WHERE enumtypid = (SELECT oid FROM pg_type WHERE typname = 'campaigntype')
                ORDER BY enumsortorder
            """))
            
            new_values = [row[0] for row in result]
            print(f"\n✅ New enum values: {new_values}")
            
            trans.commit()
            print("\n🎉 campaigntype enum fixed successfully!")
            
        except Exception as e:
            trans.rollback()
            print(f"\n❌ Error: {e}")
            import traceback
            traceback.print_exc()
            raise

if __name__ == "__main__":
    fix_campaigntype_enum()

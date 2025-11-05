#!/usr/bin/env python3
"""
Fix campaigntype enum to include all valid values
Fixes error: invalid input value for enum campaigntype: "one_time"
"""

from app.core.database import engine
from sqlalchemy import text

def fix_campaign_type_enum():
    """Update campaigntype enum to include one_time, sequence, drip, follow_up"""
    
    print("=" * 80)
    print("🔧 FIXING CAMPAIGN TYPE ENUM")
    print("=" * 80)
    
    with engine.connect() as conn:
        # Start transaction
        trans = conn.begin()
        
        try:
            print("\n📊 Checking current campaigntype enum values...")
            
            # Check if enum exists
            result = conn.execute(text("""
                SELECT EXISTS (
                    SELECT 1 FROM pg_type WHERE typname = 'campaigntype'
                )
            """))
            enum_exists = result.scalar()
            
            if enum_exists:
                # Check current enum values
                result = conn.execute(text("""
                    SELECT enumlabel 
                    FROM pg_enum 
                    WHERE enumtypid = (SELECT oid FROM pg_type WHERE typname = 'campaigntype')
                    ORDER BY enumsortorder
                """))
                
                current_values = [row[0] for row in result]
                print(f"   Current values: {current_values}")
            else:
                print("   Enum doesn't exist yet")
                current_values = []
            
            # Expected values from Python model
            expected_values = ['one_time', 'sequence', 'drip', 'follow_up']
            print(f"\n   Expected values: {expected_values}")
            
            # Check if all values are present
            missing_values = [v for v in expected_values if v not in current_values]
            
            if missing_values:
                print(f"\n⚠️  Missing values: {missing_values}")
                print("   Recreating enum with all required values...")
                
                # Drop and recreate enum
                # First, we need to drop the campaigns table constraint
                conn.execute(text("ALTER TABLE campaigns ALTER COLUMN campaign_type DROP DEFAULT"))
                conn.execute(text("ALTER TABLE campaigns ALTER COLUMN campaign_type TYPE VARCHAR"))
                
                # Drop the old enum
                conn.execute(text("DROP TYPE IF EXISTS campaigntype CASCADE"))
                
                # Create new enum with all values
                conn.execute(text("""
                    CREATE TYPE campaigntype AS ENUM (
                        'one_time',
                        'sequence',
                        'drip',
                        'follow_up'
                    )
                """))
                
                print("   ✅ Enum recreated with all values")
                
                # Restore column type and default
                conn.execute(text("ALTER TABLE campaigns ALTER COLUMN campaign_type TYPE campaigntype USING campaign_type::text::campaigntype"))
                conn.execute(text("ALTER TABLE campaigns ALTER COLUMN campaign_type SET DEFAULT 'one_time'::campaigntype"))
                
                print("   ✅ Campaigns table column updated")
            else:
                print("\n✅ All values already present in enum")
            
            # Verify final values
            result = conn.execute(text("""
                SELECT enumlabel 
                FROM pg_enum 
                WHERE enumtypid = (SELECT oid FROM pg_type WHERE typname = 'campaigntype')
                ORDER BY enumsortorder
            """))
            
            final_values = [row[0] for row in result]
            print(f"\n📋 Final enum values: {final_values}")
            
            # Commit transaction
            trans.commit()
            
            print("\n" + "=" * 80)
            print("✅ SUCCESS! Campaign type enum fixed")
            print("=" * 80)
            print("\n🎯 You can now create campaigns with type: one_time, sequence, drip, follow_up")
            print("🚀 Try creating a campaign again - it should work now!")
            
        except Exception as e:
            trans.rollback()
            print(f"\n❌ Error: {e}")
            raise

if __name__ == "__main__":
    fix_campaign_type_enum()

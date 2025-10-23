"""
Fix corrupted invitation status enum
The enum exists but has no values - need to drop and recreate
"""

from app.core.database import engine
from sqlalchemy import text

def fix_enum():
    with engine.begin() as conn:
        print("🔧 Fixing corrupted invitation status enum...")
        
        # Step 1: Change column to text temporarily
        print("\nStep 1: Converting status column to text...")
        try:
            conn.execute(text("""
                ALTER TABLE invitations 
                ALTER COLUMN status TYPE VARCHAR(50);
            """))
            print("✅ Column converted to text")
        except Exception as e:
            print(f"⚠️  Column conversion: {e}")
        
        # Step 2: Drop the corrupted enum
        print("\nStep 2: Dropping corrupted enum...")
        try:
            conn.execute(text("""
                DROP TYPE IF EXISTS invitationstatus CASCADE;
            """))
            print("✅ Enum dropped")
        except Exception as e:
            print(f"⚠️  Enum drop: {e}")
        
        # Step 3: Create enum with correct values
        print("\nStep 3: Creating new enum with values...")
        conn.execute(text("""
            CREATE TYPE invitationstatus AS ENUM (
                'pending',
                'accepted', 
                'declined',
                'expired',
                'cancelled'
            );
        """))
        print("✅ Enum created with values")
        
        # Step 4: Convert column back to enum
        print("\nStep 4: Converting column back to enum...")
        conn.execute(text("""
            ALTER TABLE invitations 
            ALTER COLUMN status TYPE invitationstatus 
            USING status::invitationstatus;
        """))
        print("✅ Column converted to enum")
        
        # Step 5: Set default
        print("\nStep 5: Setting default value...")
        conn.execute(text("""
            ALTER TABLE invitations 
            ALTER COLUMN status SET DEFAULT 'pending'::invitationstatus;
        """))
        print("✅ Default set")
        
        # Step 6: Verify
        print("\nStep 6: Verifying...")
        result = conn.execute(text("""
            SELECT e.enumlabel
            FROM pg_enum e
            JOIN pg_type t ON e.enumtypid = t.oid
            WHERE t.typname = 'invitationstatus'
            ORDER BY e.enumsortorder;
        """))
        
        values = [row[0] for row in result]
        print("✅ Enum values in database:")
        for v in values:
            print(f"   - {v}")
        
        print("\n🎉 Enum fix complete!")

if __name__ == "__main__":
    try:
        fix_enum()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()

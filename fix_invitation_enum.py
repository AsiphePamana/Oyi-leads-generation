"""
Fix invitation status enum in database
Run this to create the missing enum type and fix the column
"""

from app.core.database import engine
from sqlalchemy import text

def fix_invitation_enum():
    with engine.begin() as conn:
        print("🔧 Fixing invitation status enum...")
        
        # Step 1: Create the enum type if it doesn't exist
        print("Step 1: Creating invitationstatus enum type...")
        conn.execute(text("""
            DO $$ BEGIN
                CREATE TYPE invitationstatus AS ENUM (
                    'pending', 
                    'accepted', 
                    'declined', 
                    'expired', 
                    'cancelled'
                );
            EXCEPTION
                WHEN duplicate_object THEN null;
            END $$;
        """))
        print("✅ Enum type created/verified")
        
        # Step 2: Check if status column needs to be altered
        print("\nStep 2: Checking status column...")
        result = conn.execute(text("""
            SELECT data_type, udt_name
            FROM information_schema.columns
            WHERE table_name = 'invitations' AND column_name = 'status'
        """))
        
        row = result.fetchone()
        if row:
            print(f"Current column type: {row[0]} ({row[1]})")
            
            if row[1] != 'invitationstatus':
                print("Step 3: Altering status column to use enum...")
                
                # First, convert any existing data
                conn.execute(text("""
                    ALTER TABLE invitations 
                    ALTER COLUMN status TYPE invitationstatus 
                    USING status::invitationstatus;
                """))
                print("✅ Column altered to use enum type")
            else:
                print("✅ Column already uses correct enum type")
        else:
            print("⚠️  Status column doesn't exist - table may need to be created")
        
        # Step 4: Set default value
        print("\nStep 4: Setting default value...")
        conn.execute(text("""
            ALTER TABLE invitations 
            ALTER COLUMN status SET DEFAULT 'pending'::invitationstatus
        """))
        print("✅ Default value set to 'pending'")
        
        print("\n🎉 Invitation enum fix complete!")

if __name__ == "__main__":
    try:
        fix_invitation_enum()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure database is running")
        print("2. Check database credentials in .env")
        print("3. Verify invitations table exists")

from app.core.database import engine
from sqlalchemy import text

print("Fixing invitation enum values...")

with engine.connect() as conn:
    # Start transaction
    trans = conn.begin()
    
    try:
        # Check current enum values
        result = conn.execute(text("SELECT unnest(enum_range(NULL::invitationtype))"))
        current_values = [row[0] for row in result]
        print(f"Current enum values: {current_values}")
        
        # Drop and recreate the enum with correct values
        print("Dropping old enum...")
        conn.execute(text("ALTER TABLE invitations ALTER COLUMN invitation_type TYPE varchar(50)"))
        conn.execute(text("DROP TYPE IF EXISTS invitationtype CASCADE"))
        
        print("Creating new enum...")
        conn.execute(text("CREATE TYPE invitationtype AS ENUM ('organization', 'team', 'super_admin')"))
        
        print("Updating column type...")
        conn.execute(text("ALTER TABLE invitations ALTER COLUMN invitation_type TYPE invitationtype USING invitation_type::invitationtype"))
        
        # Do the same for status
        print("Fixing status enum...")
        conn.execute(text("ALTER TABLE invitations ALTER COLUMN status TYPE varchar(50)"))
        conn.execute(text("DROP TYPE IF EXISTS invitationstatus CASCADE"))
        conn.execute(text("CREATE TYPE invitationstatus AS ENUM ('pending', 'accepted', 'declined', 'expired', 'cancelled')"))
        conn.execute(text("ALTER TABLE invitations ALTER COLUMN status TYPE invitationstatus USING status::invitationstatus"))
        
        trans.commit()
        print("✅ SUCCESS! Enum values fixed")
        
        # Verify
        result = conn.execute(text("SELECT unnest(enum_range(NULL::invitationtype))"))
        new_values = [row[0] for row in result]
        print(f"New enum values: {new_values}")
        
    except Exception as e:
        trans.rollback()
        print(f"❌ ERROR: {e}")
        raise

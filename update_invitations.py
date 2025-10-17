"""
Update Invitations Table for Super Admin Invites
Adds metadata column and updates enums
"""

from sqlalchemy import text
from app.core.database import engine

def update_invitations():
    print("🔧 Updating invitations table...")
    
    with engine.connect() as conn:
        # Add metadata column if it doesn't exist
        try:
            conn.execute(text("""
                ALTER TABLE invitations 
                ADD COLUMN IF NOT EXISTS metadata JSONB
            """))
            conn.commit()
            print("  ✅ Added metadata column")
        except Exception as e:
            print(f"  ⚠️  Metadata column: {e}")
        
        # Update InvitationType enum to include SUPER_ADMIN
        try:
            conn.execute(text("""
                ALTER TYPE invitationtype ADD VALUE IF NOT EXISTS 'super_admin'
            """))
            conn.commit()
            print("  ✅ Added 'super_admin' to InvitationType enum")
        except Exception as e:
            print(f"  ⚠️  InvitationType enum: {e}")
        
        # Update InvitationStatus enum to include CANCELLED
        try:
            conn.execute(text("""
                ALTER TYPE invitationstatus ADD VALUE IF NOT EXISTS 'cancelled'
            """))
            conn.commit()
            print("  ✅ Added 'cancelled' to InvitationStatus enum")
        except Exception as e:
            print(f"  ⚠️  InvitationStatus enum: {e}")
        
        # Rename invited_by_user_id to invited_by_id if needed
        try:
            conn.execute(text("""
                ALTER TABLE invitations 
                RENAME COLUMN invited_by_user_id TO invited_by_id
            """))
            conn.commit()
            print("  ✅ Renamed invited_by_user_id to invited_by_id")
        except Exception as e:
            if 'does not exist' in str(e):
                print("  ⚠️  Column already renamed or doesn't exist")
            else:
                print(f"  ⚠️  Rename column: {e}")
    
    print("\n✅ Invitations table updated successfully!")

if __name__ == "__main__":
    try:
        update_invitations()
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()

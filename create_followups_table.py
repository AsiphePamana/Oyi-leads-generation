#!/usr/bin/env python3
"""Create followups table directly"""

from app.core.database import engine
from sqlalchemy import text

def create_followups_table():
    """Create followups table with all columns and constraints"""
    
    with engine.connect() as conn:
        trans = conn.begin()
        
        try:
            print("🔧 Creating followups table...")
            
            # Create enums first
            print("\n📋 Creating enums...")
            conn.execute(text("""
                DO $$ BEGIN
                    CREATE TYPE followuptype AS ENUM ('FIRST', 'SECOND', 'CUSTOM');
                EXCEPTION
                    WHEN duplicate_object THEN null;
                END $$;
            """))
            
            conn.execute(text("""
                DO $$ BEGIN
                    CREATE TYPE followupstatus AS ENUM ('PENDING', 'SCHEDULED', 'SENT', 'FAILED', 'CANCELLED');
                EXCEPTION
                    WHEN duplicate_object THEN null;
                END $$;
            """))
            
            print("✅ Enums created")
            
            # Create followups table
            print("\n📋 Creating followups table...")
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS followups (
                    id SERIAL PRIMARY KEY,
                    lead_id INTEGER NOT NULL REFERENCES leads(id),
                    campaign_id INTEGER REFERENCES campaigns(id),
                    email_send_id INTEGER REFERENCES email_sends(id),
                    user_id INTEGER NOT NULL REFERENCES users(id),
                    organization_id INTEGER NOT NULL REFERENCES organizations(id),
                    followup_type followuptype NOT NULL DEFAULT 'FIRST',
                    followup_number INTEGER NOT NULL DEFAULT 1,
                    status followupstatus NOT NULL DEFAULT 'PENDING',
                    subject VARCHAR(500),
                    body TEXT,
                    template_id INTEGER REFERENCES email_templates(id),
                    scheduled_at TIMESTAMP WITH TIME ZONE NOT NULL,
                    sent_at TIMESTAMP WITH TIME ZONE,
                    responded_at TIMESTAMP WITH TIME ZONE,
                    response_content TEXT,
                    notes TEXT,
                    error_message TEXT,
                    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
                    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
                );
            """))
            
            print("✅ Table created")
            
            # Create indexes
            print("\n📋 Creating indexes...")
            conn.execute(text("CREATE INDEX IF NOT EXISTS ix_followups_id ON followups(id);"))
            conn.execute(text("CREATE INDEX IF NOT EXISTS ix_followups_lead_id ON followups(lead_id);"))
            conn.execute(text("CREATE INDEX IF NOT EXISTS ix_followups_campaign_id ON followups(campaign_id);"))
            conn.execute(text("CREATE INDEX IF NOT EXISTS ix_followups_user_id ON followups(user_id);"))
            conn.execute(text("CREATE INDEX IF NOT EXISTS ix_followups_organization_id ON followups(organization_id);"))
            conn.execute(text("CREATE INDEX IF NOT EXISTS ix_followups_status ON followups(status);"))
            conn.execute(text("CREATE INDEX IF NOT EXISTS ix_followups_scheduled_at ON followups(scheduled_at);"))
            
            print("✅ Indexes created")
            
            # Verify table exists
            result = conn.execute(text("""
                SELECT column_name, data_type 
                FROM information_schema.columns 
                WHERE table_name = 'followups'
                ORDER BY ordinal_position;
            """))
            
            print("\n📊 Followups table columns:")
            for row in result:
                print(f"   - {row[0]}: {row[1]}")
            
            trans.commit()
            print("\n🎉 Followups table created successfully!")
            
        except Exception as e:
            trans.rollback()
            print(f"\n❌ Error: {e}")
            import traceback
            traceback.print_exc()
            raise

if __name__ == "__main__":
    create_followups_table()

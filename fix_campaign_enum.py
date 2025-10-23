#!/usr/bin/env python3
"""Fix campaign status enum by removing sending and sent values"""

from app.core.database import engine
from sqlalchemy import text

def fix_campaign_enum():
    """Remove 'sending' and 'sent' from campaignstatus enum"""
    
    with engine.connect() as conn:
        # Start transaction
        trans = conn.begin()
        
        try:
            print("🔧 Fixing campaignstatus enum...")
            
            # Check current enum values
            result = conn.execute(text("""
                SELECT enumlabel 
                FROM pg_enum 
                WHERE enumtypid = (SELECT oid FROM pg_type WHERE typname = 'campaignstatus')
                ORDER BY enumsortorder
            """))
            
            current_values = [row[0] for row in result]
            print(f"\n📋 Current enum values: {current_values}")
            
            if 'sending' in current_values or 'sent' in current_values:
                print("\n⚠️  Found 'sending' and/or 'sent' in enum - removing them...")
                
                # Recreate enum without sending and sent
                conn.execute(text("DROP TYPE IF EXISTS campaignstatus CASCADE"))
                conn.execute(text("""
                    CREATE TYPE campaignstatus AS ENUM (
                        'draft', 
                        'scheduled', 
                        'running', 
                        'paused', 
                        'completed', 
                        'cancelled'
                    )
                """))
                
                print("✅ Enum recreated without 'sending' and 'sent'")
            else:
                print("✅ Enum already correct - no 'sending' or 'sent' values found")
            
            # Verify new values
            result = conn.execute(text("""
                SELECT enumlabel 
                FROM pg_enum 
                WHERE enumtypid = (SELECT oid FROM pg_type WHERE typname = 'campaignstatus')
                ORDER BY enumsortorder
            """))
            
            new_values = [row[0] for row in result]
            print(f"\n✅ New enum values: {new_values}")
            
            trans.commit()
            print("\n🎉 Campaign enum fixed successfully!")
            
        except Exception as e:
            trans.rollback()
            print(f"\n❌ Error: {e}")
            raise

if __name__ == "__main__":
    fix_campaign_enum()

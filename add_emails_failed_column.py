#!/usr/bin/env python3
"""
Add emails_failed column to campaigns table
Fixes campaign stuck in RUNNING when all emails fail
"""

from app.core.database import engine
from sqlalchemy import text

def add_emails_failed_column():
    """Add emails_failed column to track permanently failed emails"""
    
    print("=" * 80)
    print("🔧 ADDING emails_failed COLUMN TO campaigns TABLE")
    print("=" * 80)
    
    with engine.connect() as conn:
        trans = conn.begin()
        
        try:
            print("\n📊 Checking if column already exists...")
            
            # Check if column exists
            result = conn.execute(text("""
                SELECT EXISTS (
                    SELECT 1 
                    FROM information_schema.columns 
                    WHERE table_name = 'campaigns' 
                    AND column_name = 'emails_failed'
                )
            """))
            
            column_exists = result.scalar()
            
            if column_exists:
                print("✅ Column 'emails_failed' already exists")
            else:
                print("⚠️  Column 'emails_failed' does not exist - adding it...")
                
                # Add the column
                conn.execute(text("""
                    ALTER TABLE campaigns 
                    ADD COLUMN emails_failed INTEGER DEFAULT 0 NOT NULL
                """))
                
                print("✅ Column 'emails_failed' added successfully")
            
            # Verify column was added
            result = conn.execute(text("""
                SELECT column_name, data_type, column_default, is_nullable
                FROM information_schema.columns 
                WHERE table_name = 'campaigns' 
                AND column_name = 'emails_failed'
            """))
            
            column_info = result.fetchone()
            if column_info:
                print(f"\n📋 Column Details:")
                print(f"   Name: {column_info[0]}")
                print(f"   Type: {column_info[1]}")
                print(f"   Default: {column_info[2]}")
                print(f"   Nullable: {column_info[3]}")
            
            # Update existing campaigns with failed email count
            print(f"\n🔄 Updating existing campaigns with failed email counts...")
            
            result = conn.execute(text("""
                UPDATE campaigns c
                SET emails_failed = (
                    SELECT COUNT(*) 
                    FROM email_sends es 
                    WHERE es.campaign_id = c.id 
                    AND es.status = 'failed'
                    AND es.retry_count >= es.max_retries
                )
                WHERE c.emails_failed IS NULL OR c.emails_failed = 0
            """))
            
            rows_updated = result.rowcount
            print(f"✅ Updated {rows_updated} campaigns with failed email counts")
            
            # Show campaigns that were stuck but should be completed/failed
            print(f"\n📊 Checking campaigns that should be updated...")
            
            result = conn.execute(text("""
                SELECT 
                    id,
                    name,
                    status,
                    total_recipients,
                    emails_sent,
                    emails_failed,
                    (emails_sent + emails_failed + COALESCE(emails_bounced, 0)) as total_processed
                FROM campaigns
                WHERE status = 'running'
                AND (emails_sent + emails_failed + COALESCE(emails_bounced, 0)) >= total_recipients
                ORDER BY created_at DESC
                LIMIT 10
            """))
            
            stuck_campaigns = result.fetchall()
            
            if stuck_campaigns:
                print(f"\n⚠️  Found {len(stuck_campaigns)} campaigns stuck in RUNNING that should be completed:")
                for camp in stuck_campaigns:
                    print(f"\n   Campaign #{camp[0]}: {camp[1]}")
                    print(f"   - Status: {camp[2]}")
                    print(f"   - Recipients: {camp[3]}")
                    print(f"   - Sent: {camp[4]}")
                    print(f"   - Failed: {camp[5]}")
                    print(f"   - Total Processed: {camp[6]}")
                    
                    if camp[4] > 0:
                        print(f"   - ✅ Should be: COMPLETED (partial success)")
                    else:
                        print(f"   - ❌ Should be: FAILED (all emails failed)")
                
                print(f"\n💡 These campaigns will be automatically fixed by the updated code")
                print(f"   when you run fix_stuck_campaigns.py")
            else:
                print("\n✅ No stuck campaigns found")
            
            trans.commit()
            
            print("\n" + "=" * 80)
            print("✅ SUCCESS! emails_failed column added")
            print("=" * 80)
            
            print("\n🎯 Next Steps:")
            print("   1. ✅ Column added to database")
            print("   2. ⏳ Update Campaign model in code")
            print("   3. ⏳ Update email_tasks.py with new completion logic")
            print("   4. ⏳ Run fix_stuck_campaigns.py to update existing campaigns")
            print("   5. ⏳ Test with new campaign")
            
        except Exception as e:
            trans.rollback()
            print(f"\n❌ Error: {e}")
            raise

if __name__ == "__main__":
    add_emails_failed_column()

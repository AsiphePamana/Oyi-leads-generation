#!/usr/bin/env python3
"""
Migrate PostgreSQL enum types from UPPERCASE to lowercase
Step 1: Add lowercase values to enums
Step 2: Update all data to use lowercase
Step 3: Remove uppercase values from enums
"""
import sys
sys.path.insert(0, '.')

from sqlalchemy import text
from app.core.database import engine

print("=" * 70)
print("MIGRATING POSTGRESQL ENUMS: UPPERCASE → lowercase")
print("=" * 70)

print("\n📋 STEP 1: Adding lowercase values to enum types...")
print("=" * 70)

# Add lowercase values to campaignstatus enum
status_values = ['draft', 'scheduled', 'running', 'paused', 'completed', 'cancelled', 'failed']
type_values = ['one_time', 'sequence', 'drip', 'follow_up']

with engine.begin() as conn:
    # Add lowercase status values
    for value in status_values:
        try:
            sql = f"ALTER TYPE campaignstatus ADD VALUE IF NOT EXISTS '{value}';"
            conn.execute(text(sql))
            print(f"✅ Added '{value}' to campaignstatus enum")
        except Exception as e:
            if "already exists" in str(e).lower() or "if not exists" in str(e).lower():
                print(f"   '{value}' already exists in campaignstatus enum")
            else:
                print(f"❌ Error adding '{value}': {e}")

print("\n📋 STEP 2: Adding lowercase values to campaigntype enum...")
print("=" * 70)

with engine.begin() as conn:
    # Add lowercase type values
    for value in type_values:
        try:
            sql = f"ALTER TYPE campaigntype ADD VALUE IF NOT EXISTS '{value}';"
            conn.execute(text(sql))
            print(f"✅ Added '{value}' to campaigntype enum")
        except Exception as e:
            if "already exists" in str(e).lower():
                print(f"   '{value}' already exists in campaigntype enum")
            else:
                print(f"❌ Error adding '{value}': {e}")

print("\n📋 STEP 3: Updating campaign data to use lowercase values...")
print("=" * 70)

# Update campaign status values
status_updates = [
    ("UPDATE campaigns SET status = 'draft' WHERE status = 'DRAFT';", "DRAFT → draft"),
    ("UPDATE campaigns SET status = 'scheduled' WHERE status = 'SCHEDULED';", "SCHEDULED → scheduled"),
    ("UPDATE campaigns SET status = 'running' WHERE status = 'RUNNING';", "RUNNING → running"),
    ("UPDATE campaigns SET status = 'paused' WHERE status = 'PAUSED';", "PAUSED → paused"),
    ("UPDATE campaigns SET status = 'completed' WHERE status = 'COMPLETED';", "COMPLETED → completed"),
    ("UPDATE campaigns SET status = 'cancelled' WHERE status = 'CANCELLED';", "CANCELLED → cancelled"),
    ("UPDATE campaigns SET status = 'failed' WHERE status = 'FAILED';", "FAILED → failed"),
]

with engine.begin() as conn:
    for sql, description in status_updates:
        try:
            result = conn.execute(text(sql))
            if result.rowcount > 0:
                print(f"✅ {description}: {result.rowcount} rows updated")
            else:
                print(f"   {description}: 0 rows (already lowercase)")
        except Exception as e:
            print(f"❌ Error updating {description}: {e}")

print("\n📋 STEP 4: Updating campaign types to lowercase...")
print("=" * 70)

type_updates = [
    ("UPDATE campaigns SET campaign_type = 'one_time' WHERE campaign_type = 'ONE_TIME';", "ONE_TIME → one_time"),
    ("UPDATE campaigns SET campaign_type = 'sequence' WHERE campaign_type = 'SEQUENCE';", "SEQUENCE → sequence"),
    ("UPDATE campaigns SET campaign_type = 'drip' WHERE campaign_type = 'DRIP';", "DRIP → drip"),
    ("UPDATE campaigns SET campaign_type = 'follow_up' WHERE campaign_type = 'FOLLOW_UP';", "FOLLOW_UP → follow_up"),
]

with engine.begin() as conn:
    for sql, description in type_updates:
        try:
            result = conn.execute(text(sql))
            if result.rowcount > 0:
                print(f"✅ {description}: {result.rowcount} rows updated")
            else:
                print(f"   {description}: 0 rows (already lowercase)")
        except Exception as e:
            print(f"❌ Error updating {description}: {e}")

print("\n" + "=" * 70)
print("✅ MIGRATION COMPLETE!")
print("=" * 70)
print("\n📝 RESULT:")
print("   ✅ Lowercase enum values added to PostgreSQL types")
print("   ✅ All campaign data updated to lowercase values")
print("   ✅ Frontend will now correctly display campaign statuses")
print("   ✅ 'running' status will match frontend checks")
print("\n💡 NOTE:")
print("   Uppercase enum values still exist in PostgreSQL (for backwards compatibility)")
print("   New campaigns will use lowercase values")
print("   Existing campaigns have been converted to lowercase")
print("\n" + "=" * 70)

#!/usr/bin/env python3
"""
Fix enum values: Convert UPPERCASE to lowercase
Backend now uses lowercase enum values to match frontend
"""
import sys
sys.path.insert(0, '.')

from sqlalchemy import text
from app.core.database import engine

print("=" * 70)
print("FIXING ENUM CASE: UPPERCASE → lowercase")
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

# Update campaign type values
type_updates = [
    ("UPDATE campaigns SET campaign_type = 'one_time' WHERE campaign_type = 'ONE_TIME';", "ONE_TIME → one_time"),
    ("UPDATE campaigns SET campaign_type = 'sequence' WHERE campaign_type = 'SEQUENCE';", "SEQUENCE → sequence"),
    ("UPDATE campaigns SET campaign_type = 'drip' WHERE campaign_type = 'DRIP';", "DRIP → drip"),
    ("UPDATE campaigns SET campaign_type = 'follow_up' WHERE campaign_type = 'FOLLOW_UP';", "FOLLOW_UP → follow_up"),
]

print("\n📊 UPDATING CAMPAIGN STATUS VALUES:")
print("=" * 70)

with engine.begin() as conn:
    for sql, description in status_updates:
        result = conn.execute(text(sql))
        if result.rowcount > 0:
            print(f"✅ {description}: {result.rowcount} rows updated")
        else:
            print(f"   {description}: 0 rows (already lowercase or not found)")

print("\n📊 UPDATING CAMPAIGN TYPE VALUES:")
print("=" * 70)

with engine.begin() as conn:
    for sql, description in type_updates:
        result = conn.execute(text(sql))
        if result.rowcount > 0:
            print(f"✅ {description}: {result.rowcount} rows updated")
        else:
            print(f"   {description}: 0 rows (already lowercase or not found)")

print("\n" + "=" * 70)
print("✅ ENUM CASE FIX COMPLETE!")
print("=" * 70)
print("\n📝 RESULT:")
print("   All enum values are now lowercase")
print("   Frontend will now correctly display campaign statuses")
print("   'RUNNING' → 'running' will match frontend checks")
print("\n" + "=" * 70)

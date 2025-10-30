#!/usr/bin/env python3
"""
Fix campaign enum case mismatch
The database has 'ONE_TIME' but the code expects 'one_time'
"""
import sys
sys.path.insert(0, '.')

from sqlalchemy import text
from app.core.database import engine

print("=" * 70)
print("FIXING CAMPAIGN ENUM CASE MISMATCH")
print("=" * 70)

# Fix the enum values to lowercase
sql_commands = [
    "UPDATE campaigns SET campaign_type = 'one_time' WHERE campaign_type = 'ONE_TIME';",
    "UPDATE campaigns SET campaign_type = 'sequence' WHERE campaign_type = 'SEQUENCE';",
    "UPDATE campaigns SET campaign_type = 'drip' WHERE campaign_type = 'DRIP';",
    "UPDATE campaigns SET campaign_type = 'follow_up' WHERE campaign_type = 'FOLLOW_UP';",
]

with engine.connect() as conn:
    for sql in sql_commands:
        print(f"\nExecuting: {sql}")
        result = conn.execute(text(sql))
        print(f"   ✅ {result.rowcount} rows updated")
    
    conn.commit()

print("\n" + "=" * 70)
print("FIX COMPLETE - Now test again!")
print("=" * 70)

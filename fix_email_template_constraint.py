#!/usr/bin/env python3
"""
Fix email_template_id NOT NULL constraint
The database has NOT NULL but code allows NULL
"""
import sys
sys.path.insert(0, '.')

from sqlalchemy import text
from app.core.database import engine

print("=" * 70)
print("FIXING email_template_id CONSTRAINT")
print("=" * 70)

# Make email_template_id nullable
sql = "ALTER TABLE campaigns ALTER COLUMN email_template_id DROP NOT NULL;"

print("\nExecuting SQL:")
print(sql)

with engine.begin() as conn:
    try:
        conn.execute(text(sql))
        print("\n✅ email_template_id is now NULLABLE")
        print("   Campaigns can now be created without a template!")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        if "does not exist" in str(e).lower():
            print("   (Constraint may already be removed)")

print("\n" + "=" * 70)

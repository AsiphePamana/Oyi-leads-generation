#!/usr/bin/env python3
"""
Check what enum values are defined in the database
"""
import sys
sys.path.insert(0, '.')

from sqlalchemy import text
from app.core.database import engine

print("=" * 70)
print("CHECKING POSTGRESQL ENUM DEFINITIONS")
print("=" * 70)

with engine.connect() as conn:
    # Check campaigntype enum
    result = conn.execute(text("""
        SELECT e.enumlabel
        FROM pg_enum e
        JOIN pg_type t ON e.enumtypid = t.oid
        WHERE t.typname = 'campaigntype'
        ORDER BY e.enumsortorder;
    """))
    
    print("\n📊 campaigntype enum values in database:")
    for row in result:
        print(f"   - '{row[0]}'")
    
    # Check campaignstatus enum  
    result = conn.execute(text("""
        SELECT e.enumlabel
        FROM pg_enum e
        JOIN pg_type t ON e.enumtypid = t.oid
        WHERE t.typname = 'campaignstatus'
        ORDER BY e.enumsortorder;
    """))
    
    print("\n📊 campaignstatus enum values in database:")
    for row in result:
        print(f"   - '{row[0]}'")

print("\n" + "=" * 70)

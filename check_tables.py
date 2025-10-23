#!/usr/bin/env python3
"""Check if package_requests table exists"""

from app.core.database import engine
from sqlalchemy import text, inspect

def check_tables():
    """Check what tables exist"""
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    
    print(f"\n📋 Found {len(tables)} tables in database:\n")
    for table in sorted(tables):
        print(f"  • {table}")
    
    if 'package_requests' in tables:
        print(f"\n✅ package_requests table EXISTS")
        
        # Check columns
        columns = inspector.get_columns('package_requests')
        print(f"\n   Columns:")
        for col in columns:
            print(f"     - {col['name']}: {col['type']}")
    else:
        print(f"\n❌ package_requests table DOES NOT EXIST")

if __name__ == "__main__":
    check_tables()

#!/usr/bin/env python3
"""
Check actual database schema and identify issues
"""

from sqlalchemy import text, inspect
from app.core.database import SessionLocal, engine

def check_schema():
    db = SessionLocal()
    inspector = inspect(engine)
    
    try:
        print("=" * 80)
        print("DATABASE SCHEMA CHECK")
        print("=" * 80)
        print()
        
        # Check leads table columns
        print("LEADS TABLE COLUMNS:")
        print("-" * 80)
        columns = inspector.get_columns('leads')
        for col in columns:
            print(f"  {col['name']:30} {str(col['type']):20} Nullable: {col['nullable']}")
        print()
        
        # Check enum types
        print("CHECKING ENUM TYPES:")
        print("-" * 80)
        result = db.execute(text("""
            SELECT t.typname, e.enumlabel
            FROM pg_type t 
            JOIN pg_enum e ON t.oid = e.enumtypid  
            JOIN pg_catalog.pg_namespace n ON n.oid = t.typnamespace
            WHERE n.nspname = 'public'
            ORDER BY t.typname, e.enumsortorder
        """))
        
        current_enum = None
        for row in result:
            if row[0] != current_enum:
                if current_enum:
                    print()
                current_enum = row[0]
                print(f"\n{current_enum}:")
            print(f"  - {row[1]}")
        print()
        
        # Check actual values in leads table
        print("ACTUAL VALUES IN LEADS TABLE:")
        print("-" * 80)
        
        # Status values
        result = db.execute(text("""
            SELECT DISTINCT status, COUNT(*) 
            FROM leads 
            GROUP BY status 
            ORDER BY status
        """))
        print("\nStatus values:")
        for row in result:
            print(f"  {row[0]}: {row[1]} leads")
        
        # Email outreach status values
        result = db.execute(text("""
            SELECT DISTINCT email_outreach_status, COUNT(*) 
            FROM leads 
            GROUP BY email_outreach_status 
            ORDER BY email_outreach_status
        """))
        print("\nEmail Outreach Status values:")
        for row in result:
            print(f"  {row[0]}: {row[1]} leads")
        
        # Priority values
        result = db.execute(text("""
            SELECT DISTINCT priority, COUNT(*) 
            FROM leads 
            GROUP BY priority 
            ORDER BY priority
        """))
        print("\nPriority values:")
        for row in result:
            print(f"  {row[0]}: {row[1]} leads")
        
        print()
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    check_schema()

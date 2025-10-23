#!/usr/bin/env python3
"""Add working_hours column to users table"""

from app.core.database import engine
from sqlalchemy import text

def add_working_hours_column():
    """Add working_hours column if it doesn't exist"""
    try:
        with engine.begin() as conn:
            # Check if column exists
            result = conn.execute(text("""
                SELECT column_name 
                FROM information_schema.columns 
                WHERE table_name='users' AND column_name='working_hours'
            """))
            
            if result.fetchone() is None:
                # Column doesn't exist, add it
                conn.execute(text("ALTER TABLE users ADD COLUMN working_hours TEXT"))
                print("✅ working_hours column added successfully!")
            else:
                print("✅ working_hours column already exists!")
                
    except Exception as e:
        print(f"❌ Error: {e}")
        raise

if __name__ == "__main__":
    add_working_hours_column()

"""
Add dedicated_account_manager and white_label_options to packages table

Run this migration with:
python migrations/add_advanced_features_to_packages.py
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import text
from app.core.database import engine


def upgrade():
    """Add new columns to packages table"""
    with engine.connect() as conn:
        # Add dedicated_account_manager column
        try:
            conn.execute(text("""
                ALTER TABLE packages 
                ADD COLUMN IF NOT EXISTS dedicated_account_manager BOOLEAN DEFAULT FALSE
            """))
            print("✅ Added dedicated_account_manager column")
        except Exception as e:
            print(f"⚠️  dedicated_account_manager column may already exist: {e}")
        
        # Add white_label_options column
        try:
            conn.execute(text("""
                ALTER TABLE packages 
                ADD COLUMN IF NOT EXISTS white_label_options BOOLEAN DEFAULT FALSE
            """))
            print("✅ Added white_label_options column")
        except Exception as e:
            print(f"⚠️  white_label_options column may already exist: {e}")
        
        conn.commit()
        print("\n🎉 Migration completed successfully!")
        print("\nNew advanced features added:")
        print("  • Dedicated Account Manager")
        print("  • White-label Options")


def downgrade():
    """Remove the new columns"""
    with engine.connect() as conn:
        conn.execute(text("ALTER TABLE packages DROP COLUMN IF EXISTS dedicated_account_manager"))
        conn.execute(text("ALTER TABLE packages DROP COLUMN IF EXISTS white_label_options"))
        conn.commit()
        print("✅ Migration rolled back successfully!")


if __name__ == "__main__":
    print("🚀 Running migration: Add advanced features to packages...")
    print()
    upgrade()

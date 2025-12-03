#!/usr/bin/env python3
"""
Fix Alembic Version in Production Database

This script resets the alembic_version table to a valid migration revision.
Run this on Render or locally with access to the production database.
"""

import os
import sys
from sqlalchemy import create_engine, text

# The last valid migration before the problematic ones
VALID_REVISION = 'd4dea0a5ef03'

def fix_alembic_version():
    """Reset alembic_version to a valid revision"""
    
    print("=" * 70)
    print("ALEMBIC VERSION FIX SCRIPT")
    print("=" * 70)
    print()
    
    # Get database URL from environment
    db_url = os.environ.get('DATABASE_URL')
    
    if not db_url:
        print("❌ ERROR: DATABASE_URL environment variable not set")
        print()
        print("Please set DATABASE_URL to your PostgreSQL connection string:")
        print("export DATABASE_URL='postgresql://user:pass@host:port/dbname'")
        sys.exit(1)
    
    print(f"✓ Database URL found")
    print(f"  Connecting to database...")
    
    try:
        # Create engine
        engine = create_engine(db_url)
        
        with engine.connect() as conn:
            # Check current version
            print()
            print("Step 1: Checking current alembic version...")
            result = conn.execute(text('SELECT version_num FROM alembic_version'))
            current_version = result.fetchone()
            
            if current_version:
                current_version = current_version[0]
                print(f"  Current version: {current_version}")
                
                # Check if it's one of the problematic versions
                problematic = ['1d49f5772198', 'f8a3c9d71234', 'e5a2b7c98712']
                
                if current_version in problematic:
                    print(f"  ⚠️  This is a problematic version!")
                    print()
                    print("Step 2: Updating to valid version...")
                    
                    # Update to valid version
                    conn.execute(
                        text("UPDATE alembic_version SET version_num = :version"),
                        {"version": VALID_REVISION}
                    )
                    conn.commit()
                    
                    print(f"  ✅ Updated to: {VALID_REVISION}")
                    
                    # Verify
                    print()
                    print("Step 3: Verifying update...")
                    result = conn.execute(text('SELECT version_num FROM alembic_version'))
                    new_version = result.fetchone()[0]
                    print(f"  New version: {new_version}")
                    
                    if new_version == VALID_REVISION:
                        print()
                        print("=" * 70)
                        print("✅ SUCCESS!")
                        print("=" * 70)
                        print()
                        print("The alembic_version has been reset to a valid migration.")
                        print("You can now redeploy your application on Render.")
                        print()
                        print("Expected behavior:")
                        print("  - Migrations will run successfully")
                        print("  - No 'Can't locate revision' errors")
                        print("  - Application will start normally")
                        print()
                    else:
                        print()
                        print("❌ ERROR: Version update failed")
                        sys.exit(1)
                        
                elif current_version == VALID_REVISION:
                    print(f"  ✅ Already at valid version: {VALID_REVISION}")
                    print()
                    print("No update needed. The database is already at a valid migration.")
                    
                else:
                    print(f"  ℹ️  Current version is different: {current_version}")
                    print()
                    print("This might be a newer migration. Checking if it's valid...")
                    
                    # Check if current version exists in migrations
                    import os
                    versions_dir = 'migrations/versions'
                    
                    if os.path.exists(versions_dir):
                        migration_files = [f for f in os.listdir(versions_dir) 
                                         if f.endswith('.py') and current_version in f]
                        
                        if migration_files:
                            print(f"  ✅ Migration file exists: {migration_files[0]}")
                            print()
                            print("The current version is valid. No action needed.")
                        else:
                            print(f"  ⚠️  Migration file not found for: {current_version}")
                            print()
                            print("You may need to reset to a valid version.")
                            print(f"Run this script with --force to reset to {VALID_REVISION}")
                    
            else:
                print("  ⚠️  No version found in alembic_version table")
                print()
                print("This might be a fresh database. Alembic will set the version on first run.")
                
    except Exception as e:
        print()
        print("❌ ERROR:")
        print(f"  {str(e)}")
        print()
        print("Troubleshooting:")
        print("  1. Check that DATABASE_URL is correct")
        print("  2. Verify database is accessible")
        print("  3. Ensure you have permission to update the database")
        sys.exit(1)

if __name__ == "__main__":
    fix_alembic_version()

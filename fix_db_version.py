#!/usr/bin/env python3
"""
Quick database version fix script
Runs before migrations to fix problematic alembic versions
"""
import os
import sys

def fix_version():
    """Fix alembic version if it's problematic"""
    try:
        from sqlalchemy import create_engine, text
        
        db_url = os.environ.get('DATABASE_URL')
        if not db_url:
            print("⚠️  No DATABASE_URL found, skipping version check")
            return True
        
        print("🔍 Checking alembic version...")
        
        engine = create_engine(db_url)
        with engine.connect() as conn:
            # Get current version
            result = conn.execute(text('SELECT version_num FROM alembic_version'))
            row = result.fetchone()
            
            if not row:
                print("ℹ️  No alembic version found (fresh database)")
                return True
            
            current_version = row[0]
            print(f"📌 Current version: {current_version}")
            
            # Check if it's problematic
            problematic_versions = ['1d49f5772198', 'f8a3c9d71234', 'e5a2b7c98712']
            
            if current_version in problematic_versions:
                print(f"⚠️  Found problematic version: {current_version}")
                print(f"🔧 Fixing to: d4dea0a5ef03")
                
                # Fix it
                conn.execute(text("UPDATE alembic_version SET version_num = 'd4dea0a5ef03'"))
                conn.commit()
                
                # Verify
                result = conn.execute(text('SELECT version_num FROM alembic_version'))
                new_version = result.fetchone()[0]
                
                if new_version == 'd4dea0a5ef03':
                    print(f"✅ Version successfully fixed to: {new_version}")
                    return True
                else:
                    print(f"❌ Fix failed, version is: {new_version}")
                    return False
            else:
                print(f"✅ Version is OK: {current_version}")
                return True
                
    except Exception as e:
        print(f"❌ Error during version check: {e}")
        print(f"   Type: {type(e).__name__}")
        import traceback
        traceback.print_exc()
        # Don't fail the deployment, just warn
        print("⚠️  Continuing anyway...")
        return True

if __name__ == "__main__":
    success = fix_version()
    sys.exit(0 if success else 1)

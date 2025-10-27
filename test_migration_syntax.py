#!/usr/bin/env python3
"""
Test migration files for syntax errors before deploying
"""
import sys
import importlib.util
from pathlib import Path

def test_migration_file(file_path):
    """Test if a migration file has valid Python syntax"""
    print(f"\n🔍 Testing: {file_path.name}")
    
    try:
        # Load the module
        spec = importlib.util.spec_from_file_location("migration_module", file_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        
        # Check if required functions exist
        if not hasattr(module, 'upgrade'):
            print(f"   ❌ Missing upgrade() function")
            return False
            
        if not hasattr(module, 'downgrade'):
            print(f"   ❌ Missing downgrade() function")
            return False
        
        # Check if revision identifiers exist
        if not hasattr(module, 'revision'):
            print(f"   ❌ Missing revision identifier")
            return False
            
        if not hasattr(module, 'down_revision'):
            print(f"   ❌ Missing down_revision identifier")
            return False
        
        print(f"   ✅ Syntax valid")
        print(f"   📝 Revision: {module.revision}")
        print(f"   📝 Down revision: {module.down_revision}")
        return True
        
    except SyntaxError as e:
        print(f"   ❌ Syntax Error: {e}")
        return False
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False

def main():
    """Test all migration files"""
    print("=" * 60)
    print("🧪 TESTING MIGRATION FILES")
    print("=" * 60)
    
    migrations_dir = Path(__file__).parent / "migrations" / "versions"
    
    if not migrations_dir.exists():
        print(f"\n❌ Migrations directory not found: {migrations_dir}")
        return 1
    
    # Get all Python migration files
    migration_files = sorted([
        f for f in migrations_dir.glob("*.py")
        if f.name != "__init__.py" and not f.name.startswith(".")
    ])
    
    if not migration_files:
        print(f"\n⚠️  No migration files found in {migrations_dir}")
        return 1
    
    print(f"\nFound {len(migration_files)} migration files")
    
    # Test each file
    failed_files = []
    for file_path in migration_files:
        if not test_migration_file(file_path):
            failed_files.append(file_path.name)
    
    # Summary
    print("\n" + "=" * 60)
    if failed_files:
        print(f"❌ {len(failed_files)} MIGRATION(S) FAILED:")
        for filename in failed_files:
            print(f"   - {filename}")
        print("=" * 60)
        return 1
    else:
        print(f"✅ ALL {len(migration_files)} MIGRATIONS PASSED!")
        print("=" * 60)
        return 0

if __name__ == "__main__":
    sys.exit(main())

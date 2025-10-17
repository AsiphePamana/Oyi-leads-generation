"""
Quick Test Script for All Features
Run this to verify implementations
"""

import sys
from sqlalchemy import inspect
from app.core.database import SessionLocal, engine
from app.models.package import Package
from app.models.organization import Organization
from app.models.api_usage import APIQuota, APIUsageLog, APINotification

def test_database_tables():
    """Test if all tables exist"""
    print("\n🔍 Testing Database Tables...")
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    
    required_tables = [
        'packages',
        'organizations',
        'api_quotas',
        'api_usage_logs',
        'api_notifications'
    ]
    
    missing = []
    for table in required_tables:
        if table in tables:
            print(f"  ✅ {table} exists")
        else:
            print(f"  ❌ {table} MISSING")
            missing.append(table)
    
    if missing:
        print(f"\n❌ Missing tables: {missing}")
        print("Run: alembic upgrade head")
        return False
    
    print("\n✅ All required tables exist!")
    return True


def test_package_model():
    """Test Package model"""
    print("\n🔍 Testing Package Model...")
    db = SessionLocal()
    
    try:
        # Check if packages table has trial fields
        from sqlalchemy import text
        result = db.execute(text("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name = 'packages'
        """))
        columns = [row[0] for row in result]
        
        required_columns = ['is_trial', 'trial_duration_days']
        for col in required_columns:
            if col in columns:
                print(f"  ✅ Column '{col}' exists")
            else:
                print(f"  ❌ Column '{col}' MISSING")
                return False
        
        print("\n✅ Package model has trial fields!")
        return True
    
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        return False
    finally:
        db.close()


def test_organization_model():
    """Test Organization model"""
    print("\n🔍 Testing Organization Model...")
    db = SessionLocal()
    
    try:
        from sqlalchemy import text
        result = db.execute(text("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name = 'organizations'
        """))
        columns = [row[0] for row in result]
        
        required_columns = ['package_id', 'trial_start_date', 'trial_end_date', 'is_trial_expired']
        for col in required_columns:
            if col in columns:
                print(f"  ✅ Column '{col}' exists")
            else:
                print(f"  ❌ Column '{col}' MISSING")
                return False
        
        print("\n✅ Organization model has package and trial fields!")
        return True
    
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        return False
    finally:
        db.close()


def test_api_usage_models():
    """Test API Usage models"""
    print("\n🔍 Testing API Usage Models...")
    db = SessionLocal()
    
    try:
        # Test if we can query the tables
        quota_count = db.query(APIQuota).count()
        log_count = db.query(APIUsageLog).count()
        notif_count = db.query(APINotification).count()
        
        print(f"  ✅ API Quotas table accessible ({quota_count} records)")
        print(f"  ✅ API Usage Logs table accessible ({log_count} records)")
        print(f"  ✅ API Notifications table accessible ({notif_count} records)")
        
        print("\n✅ API Usage models working!")
        return True
    
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        return False
    finally:
        db.close()


def test_package_creation():
    """Test creating a package"""
    print("\n🔍 Testing Package Creation...")
    db = SessionLocal()
    
    try:
        # Check if test package already exists
        existing = db.query(Package).filter(Package.name == "test_package").first()
        if existing:
            db.delete(existing)
            db.commit()
        
        # Create test package
        package = Package(
            name="test_package",
            display_name="Test Package",
            description="Testing package creation",
            is_trial=True,
            trial_duration_days=7,
            allow_google_maps=True,
            lead_generation_limit=100
        )
        
        db.add(package)
        db.commit()
        db.refresh(package)
        
        print(f"  ✅ Package created with ID: {package.id}")
        print(f"  ✅ Trial duration: {package.trial_duration_days} days")
        print(f"  ✅ Is trial: {package.is_trial}")
        
        # Clean up
        db.delete(package)
        db.commit()
        
        print("\n✅ Package creation working!")
        return True
    
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        db.rollback()
        return False
    finally:
        db.close()


def test_imports():
    """Test if all imports work"""
    print("\n🔍 Testing Imports...")
    
    try:
        from app.services.trial_service import trial_service
        print("  ✅ trial_service imported")
        
        from app.services.api_usage_service import api_usage_service
        print("  ✅ api_usage_service imported")
        
        from app.api.v1 import packages, api_usage, trials
        print("  ✅ API modules imported")
        
        print("\n✅ All imports working!")
        return True
    
    except Exception as e:
        print(f"\n❌ Import error: {str(e)}")
        return False


def run_all_tests():
    """Run all tests"""
    print("=" * 60)
    print("🧪 RUNNING COMPREHENSIVE TESTS")
    print("=" * 60)
    
    results = {
        "Database Tables": test_database_tables(),
        "Package Model": test_package_model(),
        "Organization Model": test_organization_model(),
        "API Usage Models": test_api_usage_models(),
        "Package Creation": test_package_creation(),
        "Imports": test_imports()
    }
    
    print("\n" + "=" * 60)
    print("📊 TEST RESULTS")
    print("=" * 60)
    
    passed = 0
    failed = 0
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {test_name}")
        if result:
            passed += 1
        else:
            failed += 1
    
    print("\n" + "=" * 60)
    print(f"Total: {passed}/{len(results)} tests passed")
    
    if failed == 0:
        print("\n🎉 ALL TESTS PASSED! System is ready!")
        print("\n📋 Next Steps:")
        print("1. Start server: uvicorn app.main:app --reload")
        print("2. Seed packages: POST /api/v1/super-admin/packages/seed-defaults")
        print("3. Initialize API quotas: POST /api/v1/super-admin/usage/initialize")
        print("4. Test endpoints using TEST_ALL_FEATURES.md guide")
    else:
        print(f"\n⚠️  {failed} test(s) failed. Check errors above.")
        print("\n🔧 Troubleshooting:")
        print("1. Run migrations: alembic upgrade head")
        print("2. Check database connection in .env")
        print("3. Verify all model files exist")
    
    print("=" * 60)
    
    return failed == 0


if __name__ == "__main__":
    try:
        success = run_all_tests()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n💥 Fatal error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

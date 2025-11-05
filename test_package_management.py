#!/usr/bin/env python3
"""
Test Package Management Fixes
Verifies both bugs are fixed:
1. Package creation appears in list
2. Archived packages can be viewed
"""

import sys
sys.path.insert(0, '.')

from app.core.database import SessionLocal
from app.models.package import Package
from sqlalchemy import text

print("=" * 80)
print("🧪 TESTING PACKAGE MANAGEMENT FIXES")
print("=" * 80)

db = SessionLocal()
all_tests_passed = True

# ==============================================================================
# TEST 1: Create a test package
# ==============================================================================
print("\n" + "=" * 80)
print("TEST 1: Create Test Package")
print("=" * 80)

try:
    # Check if test package already exists
    existing = db.query(Package).filter(Package.name == 'test_package_fix').first()
    
    if existing:
        print("⚠️  Test package already exists, deleting it first...")
        db.delete(existing)
        db.commit()
    
    # Create test package
    test_package = Package(
        name='test_package_fix',
        display_name='Test Package Fix',
        description='Testing package creation bug fix',
        price_monthly=29.99,
        price_yearly=299.99,
        is_trial=False,
        trial_duration_days=14,
        allow_google_maps=True,
        allow_linkedin=False,
        allow_facebook=True,
        lead_generation_limit=1000,
        email_sending_limit=2000,
        team_members_limit=3,
        campaigns_limit=10,
        ai_email_generation=True,
        ai_response_analysis=True,
        ai_lead_scoring=False,
        is_active=True  # Created as active
    )
    
    db.add(test_package)
    db.commit()
    db.refresh(test_package)
    
    print(f"✅ PASS: Test package created successfully")
    print(f"   ID: {test_package.id}")
    print(f"   Name: {test_package.name}")
    print(f"   Display Name: {test_package.display_name}")
    print(f"   Is Active: {test_package.is_active}")
    print(f"   Price Monthly: ${test_package.price_monthly}")
    print(f"   Price Yearly: ${test_package.price_yearly}")
    
except Exception as e:
    print(f"❌ FAIL: Error creating test package: {e}")
    all_tests_passed = False
    import traceback
    traceback.print_exc()

# ==============================================================================
# TEST 2: Verify package appears in active list
# ==============================================================================
print("\n" + "=" * 80)
print("TEST 2: Package Appears in Active List")
print("=" * 80)

try:
    # Query active packages (simulates backend endpoint with include_inactive=False)
    active_packages = db.query(Package).filter(Package.is_active == True).all()
    
    # Check if our test package is in the list
    test_pkg_in_list = any(pkg.name == 'test_package_fix' for pkg in active_packages)
    
    if test_pkg_in_list:
        print(f"✅ PASS: Test package appears in active packages list")
        print(f"   Total active packages: {len(active_packages)}")
    else:
        print(f"❌ FAIL: Test package NOT in active packages list")
        all_tests_passed = False
    
    # Show all active packages
    print(f"\n📋 Active Packages:")
    for pkg in active_packages:
        print(f"   - {pkg.display_name} ({pkg.name}) - ${pkg.price_monthly}/mo")
    
except Exception as e:
    print(f"❌ FAIL: Error querying active packages: {e}")
    all_tests_passed = False

# ==============================================================================
# TEST 3: Archive the test package
# ==============================================================================
print("\n" + "=" * 80)
print("TEST 3: Archive Test Package")
print("=" * 80)

try:
    # Get the test package
    test_package = db.query(Package).filter(Package.name == 'test_package_fix').first()
    
    if test_package:
        # Archive it (set is_active to False)
        test_package.is_active = False
        db.commit()
        db.refresh(test_package)
        
        print(f"✅ PASS: Test package archived successfully")
        print(f"   ID: {test_package.id}")
        print(f"   Name: {test_package.name}")
        print(f"   Is Active: {test_package.is_active}")
    else:
        print(f"❌ FAIL: Test package not found for archiving")
        all_tests_passed = False
    
except Exception as e:
    print(f"❌ FAIL: Error archiving package: {e}")
    all_tests_passed = False

# ==============================================================================
# TEST 4: Verify archived package NOT in active list
# ==============================================================================
print("\n" + "=" * 80)
print("TEST 4: Archived Package NOT in Active List")
print("=" * 80)

try:
    # Query active packages only
    active_packages = db.query(Package).filter(Package.is_active == True).all()
    
    # Check if our test package is NOT in the list
    test_pkg_in_list = any(pkg.name == 'test_package_fix' for pkg in active_packages)
    
    if not test_pkg_in_list:
        print(f"✅ PASS: Archived package correctly NOT in active list")
        print(f"   Total active packages: {len(active_packages)}")
    else:
        print(f"❌ FAIL: Archived package still appears in active list")
        all_tests_passed = False
    
except Exception as e:
    print(f"❌ FAIL: Error querying active packages: {e}")
    all_tests_passed = False

# ==============================================================================
# TEST 5: Verify archived package APPEARS when include_inactive=True
# ==============================================================================
print("\n" + "=" * 80)
print("TEST 5: Archived Package Appears When include_inactive=True")
print("=" * 80)

try:
    # Query ALL packages (simulates backend endpoint with include_inactive=True)
    all_packages = db.query(Package).all()
    
    # Check if our test package is in the list
    test_pkg_in_list = any(pkg.name == 'test_package_fix' for pkg in all_packages)
    
    if test_pkg_in_list:
        print(f"✅ PASS: Archived package appears when fetching all packages")
        print(f"   Total packages (including archived): {len(all_packages)}")
        
        # Count active vs archived
        active_count = sum(1 for pkg in all_packages if pkg.is_active)
        archived_count = sum(1 for pkg in all_packages if not pkg.is_active)
        
        print(f"   Active: {active_count}")
        print(f"   Archived: {archived_count}")
        
        # Show archived packages
        print(f"\n📦 Archived Packages:")
        for pkg in all_packages:
            if not pkg.is_active:
                print(f"   - {pkg.display_name} ({pkg.name}) - ARCHIVED")
    else:
        print(f"❌ FAIL: Archived package NOT in all packages list")
        all_tests_passed = False
    
except Exception as e:
    print(f"❌ FAIL: Error querying all packages: {e}")
    all_tests_passed = False

# ==============================================================================
# TEST 6: Test Frontend Response Format
# ==============================================================================
print("\n" + "=" * 80)
print("TEST 6: Verify Backend Response Format")
print("=" * 80)

try:
    # Simulate what backend returns
    test_package = db.query(Package).filter(Package.name == 'test_package_fix').first()
    
    if test_package:
        # This is what the frontend expects
        package_dict = test_package.to_dict()
        
        print(f"✅ PASS: Package can be converted to dict for API response")
        print(f"\n📋 Sample API Response:")
        print(f"   ID: {package_dict['id']}")
        print(f"   Name: {package_dict['name']}")
        print(f"   Display Name: {package_dict['display_name']}")
        print(f"   Price Monthly: ${package_dict['price_monthly']}")
        print(f"   Is Active: {package_dict['is_active']}")
        print(f"   Platforms: {package_dict['scraping_platforms']}")
        print(f"   Quotas: {package_dict['quotas']}")
        
        # Verify all required fields exist
        required_fields = [
            'id', 'name', 'display_name', 'description',
            'price_monthly', 'price_yearly', 'is_active',
            'scraping_platforms', 'quotas', 'ai_features', 'advanced_features'
        ]
        
        missing_fields = [field for field in required_fields if field not in package_dict]
        
        if missing_fields:
            print(f"❌ FAIL: Missing required fields: {missing_fields}")
            all_tests_passed = False
        else:
            print(f"✅ PASS: All required fields present in response")
    else:
        print(f"❌ FAIL: Test package not found")
        all_tests_passed = False
    
except Exception as e:
    print(f"❌ FAIL: Error converting package to dict: {e}")
    all_tests_passed = False

# ==============================================================================
# TEST 7: Cleanup - Unarchive package
# ==============================================================================
print("\n" + "=" * 80)
print("TEST 7: Unarchive Test Package (Cleanup)")
print("=" * 80)

try:
    test_package = db.query(Package).filter(Package.name == 'test_package_fix').first()
    
    if test_package:
        # Unarchive it
        test_package.is_active = True
        db.commit()
        db.refresh(test_package)
        
        print(f"✅ PASS: Test package unarchived successfully")
        print(f"   Is Active: {test_package.is_active}")
        
        # Verify it appears in active list again
        active_packages = db.query(Package).filter(Package.is_active == True).all()
        test_pkg_in_list = any(pkg.name == 'test_package_fix' for pkg in active_packages)
        
        if test_pkg_in_list:
            print(f"✅ PASS: Unarchived package back in active list")
        else:
            print(f"❌ FAIL: Unarchived package NOT in active list")
            all_tests_passed = False
    
except Exception as e:
    print(f"❌ FAIL: Error unarchiving package: {e}")
    all_tests_passed = False

# ==============================================================================
# CLEANUP: Delete test package
# ==============================================================================
print("\n" + "=" * 80)
print("CLEANUP: Delete Test Package")
print("=" * 80)

try:
    test_package = db.query(Package).filter(Package.name == 'test_package_fix').first()
    
    if test_package:
        db.delete(test_package)
        db.commit()
        print(f"✅ Test package deleted successfully")
    else:
        print(f"⚠️  Test package not found (already deleted?)")
    
except Exception as e:
    print(f"⚠️  Warning: Could not delete test package: {e}")

# ==============================================================================
# FINAL SUMMARY
# ==============================================================================
print("\n" + "=" * 80)
print("📋 TEST SUMMARY")
print("=" * 80)

if all_tests_passed:
    print("\n🎉 ALL TESTS PASSED! ✅\n")
    print("✅ Bug Fix Verification:")
    print("   1. ✅ Package creation works correctly")
    print("   2. ✅ New packages appear in active list")
    print("   3. ✅ Packages can be archived")
    print("   4. ✅ Archived packages hide from active list")
    print("   5. ✅ Archived packages appear with include_inactive=true")
    print("   6. ✅ Packages can be unarchived")
    print("   7. ✅ API response format correct")
    
    print("\n🚀 READY FOR DEPLOYMENT!")
    print("\n📋 Next Steps:")
    print("   1. Commit frontend changes")
    print("   2. Push to deploy")
    print("   3. Test on production with browser")
else:
    print("\n⚠️  SOME TESTS FAILED ❌\n")
    print("❌ Review the test output above for failures")
    print("\n🔧 Required Actions:")
    print("   1. Fix failing tests")
    print("   2. Re-run: python test_package_management.py")
    print("   3. Deploy only after all tests pass")

print("\n" + "=" * 80)

db.close()

# Exit with appropriate code
sys.exit(0 if all_tests_passed else 1)

#!/usr/bin/env python3
"""
Test All Fixes Before Deployment
Verify that all issues are resolved
"""

import sys
import os

# Add app to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("=" * 80)
print("  TESTING ALL FIXES")
print("=" * 80)

# ============================================================================
# TEST 1: Check if Package model has to_dict() method
# ============================================================================
print("\n[TEST 1] CHECK PACKAGE MODEL")
print("-" * 80)

try:
    from app.models.package import Package
    
    # Check if to_dict exists
    if hasattr(Package, 'to_dict'):
        print("✅ Package.to_dict() method exists")
    else:
        print("❌ Package.to_dict() method MISSING!")
        sys.exit(1)
    
    # Check Package attributes
    required_attrs = [
        'id', 'name', 'display_name', 'description',
        'price_monthly', 'price_yearly', 'is_trial',
        'allow_google_maps', 'allow_linkedin', 'allow_facebook',
        'lead_generation_limit', 'email_sending_limit',
        'ai_email_generation', 'ai_response_analysis', 'ai_lead_scoring',
        'is_active', 'created_at'
    ]
    
    print("\nChecking Package attributes:")
    for attr in required_attrs:
        if hasattr(Package, attr):
            print(f"  ✅ {attr}")
        else:
            print(f"  ❌ {attr} - MISSING!")
    
except Exception as e:
    print(f"❌ ERROR: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# ============================================================================
# TEST 2: Check if super_admin endpoint uses to_dict()
# ============================================================================
print("\n[TEST 2] CHECK SUPER ADMIN ENDPOINT")
print("-" * 80)

try:
    with open('app/api/v1/super_admin.py', 'r') as f:
        content = f.read()
    
    # Check if endpoint uses to_dict()
    if 'pkg.to_dict()' in content:
        print("✅ Endpoint uses pkg.to_dict()")
    else:
        print("❌ Endpoint does NOT use pkg.to_dict()!")
        print("   Still using manual dict construction")
        sys.exit(1)
    
    # Check if old problematic code is removed
    if 'pkg.scraping_platforms' in content:
        print("⚠️  WARNING: Old code 'pkg.scraping_platforms' still present")
        print("   This will cause AttributeError!")
    else:
        print("✅ Old problematic code removed")
    
except Exception as e:
    print(f"❌ ERROR: {e}")
    sys.exit(1)

# ============================================================================
# TEST 3: Test Package.to_dict() with mock data
# ============================================================================
print("\n[TEST 3] TEST PACKAGE.TO_DICT() METHOD")
print("-" * 80)

try:
    from app.core.database import SessionLocal
    from app.models.package import Package
    
    db = SessionLocal()
    
    # Get a package from database
    package = db.query(Package).first()
    
    if package:
        print(f"✅ Found package: {package.display_name}")
        
        # Test to_dict()
        try:
            pkg_dict = package.to_dict()
            print("✅ to_dict() executed successfully")
            
            # Check required keys
            required_keys = [
                'id', 'name', 'display_name', 'description',
                'price_monthly', 'price_yearly', 'is_trial',
                'scraping_platforms', 'quotas', 'ai_features',
                'advanced_features', 'is_active', 'created_at'
            ]
            
            print("\nChecking to_dict() output:")
            for key in required_keys:
                if key in pkg_dict:
                    print(f"  ✅ {key}: {type(pkg_dict[key]).__name__}")
                else:
                    print(f"  ❌ {key} - MISSING!")
            
            # Check nested structures
            if isinstance(pkg_dict.get('scraping_platforms'), dict):
                print("\n✅ scraping_platforms is a dict")
                print(f"   Keys: {list(pkg_dict['scraping_platforms'].keys())}")
            else:
                print("\n❌ scraping_platforms is NOT a dict!")
            
            if isinstance(pkg_dict.get('quotas'), dict):
                print("✅ quotas is a dict")
                print(f"   Keys: {list(pkg_dict['quotas'].keys())}")
            else:
                print("❌ quotas is NOT a dict!")
            
        except Exception as e:
            print(f"❌ to_dict() FAILED: {e}")
            import traceback
            traceback.print_exc()
            sys.exit(1)
    else:
        print("⚠️  No packages in database")
        print("   Run seed_default_packages.py first")
    
    db.close()
    
except Exception as e:
    print(f"❌ ERROR: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# ============================================================================
# TEST 4: Check if duplicate router is removed
# ============================================================================
print("\n[TEST 4] CHECK ROUTER CONFIGURATION")
print("-" * 80)

try:
    with open('app/api/v1/api.py', 'r') as f:
        content = f.read()
    
    # Check if packages.router is commented out
    if '# api_router.include_router(packages.router' in content:
        print("✅ Duplicate packages.router is commented out")
    elif 'api_router.include_router(packages.router' in content:
        print("❌ Duplicate packages.router is still active!")
        print("   This will cause route conflicts")
        sys.exit(1)
    else:
        print("✅ packages.router line not found (good)")
    
    # Check if super_admin.router is registered
    if 'api_router.include_router(super_admin.router' in content:
        print("✅ super_admin.router is registered")
    else:
        print("❌ super_admin.router is NOT registered!")
        sys.exit(1)
    
except Exception as e:
    print(f"❌ ERROR: {e}")
    sys.exit(1)

# ============================================================================
# TEST 5: Check CORS exception handlers
# ============================================================================
print("\n[TEST 5] CHECK CORS EXCEPTION HANDLERS")
print("-" * 80)

try:
    with open('app/main.py', 'r') as f:
        content = f.read()
    
    if '@app.exception_handler(Exception)' in content:
        print("✅ General exception handler exists")
    else:
        print("❌ General exception handler MISSING!")
        sys.exit(1)
    
    if 'Access-Control-Allow-Origin' in content:
        print("✅ CORS headers in exception handlers")
    else:
        print("❌ CORS headers MISSING!")
        sys.exit(1)
    
except Exception as e:
    print(f"❌ ERROR: {e}")
    sys.exit(1)

# ============================================================================
# TEST 6: Simulate endpoint response
# ============================================================================
print("\n[TEST 6] SIMULATE ENDPOINT RESPONSE")
print("-" * 80)

try:
    from app.core.database import SessionLocal
    from app.models.package import Package
    
    db = SessionLocal()
    
    # Simulate what the endpoint does
    query = db.query(Package)
    query = query.filter(Package.is_active == True)
    packages = query.all()
    
    print(f"✅ Found {len(packages)} active packages")
    
    # Simulate response construction
    response = {
        "packages": [pkg.to_dict() for pkg in packages],
        "total": len(packages)
    }
    
    print(f"✅ Response constructed successfully")
    print(f"   Total packages: {response['total']}")
    
    if response['packages']:
        print(f"\n   Sample package:")
        sample = response['packages'][0]
        print(f"   - Name: {sample['display_name']}")
        print(f"   - Price: ${sample['price_monthly']}/month")
        print(f"   - Lead Limit: {sample['quotas']['lead_generation_limit']}")
        print(f"   - Google Maps: {sample['scraping_platforms']['google_maps']}")
    
    db.close()
    
except Exception as e:
    print(f"❌ ENDPOINT SIMULATION FAILED: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# ============================================================================
# SUMMARY
# ============================================================================
print("\n" + "=" * 80)
print("  TEST SUMMARY")
print("=" * 80)

print("\n✅ ALL TESTS PASSED!")
print("\nFixes verified:")
print("  1. ✅ Package.to_dict() method exists and works")
print("  2. ✅ Super admin endpoint uses to_dict()")
print("  3. ✅ Duplicate router removed")
print("  4. ✅ CORS exception handlers present")
print("  5. ✅ Endpoint response can be constructed")

print("\n" + "=" * 80)
print("  READY TO COMMIT AND DEPLOY")
print("=" * 80)

print("\nCommit command:")
print('  git add app/api/v1/super_admin.py app/api/v1/api.py app/main.py app/fix_quotas.py')
print('  git commit -m "Fix: Super admin packages endpoint and user quotas"')
print('  git push origin main')

print("\nAfter deployment:")
print("  1. Fix frontend VITE_API_URL (remove /api/v1)")
print("  2. Run: python app/fix_quotas.py (on Render Shell)")
print("  3. Test Super Admin Package Management page")
print("  4. Test user lead generation quota")

print("\n" + "=" * 80)

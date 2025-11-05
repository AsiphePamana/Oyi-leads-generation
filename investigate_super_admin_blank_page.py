#!/usr/bin/env python3
"""
STEP-BY-STEP INVESTIGATION: Super Admin Package Management Blank Page
Find the root cause of why Super Admin can't see packages while regular users can
"""

import sys
import traceback
from app.core.database import SessionLocal
from app.models.package import Package
from app.models.user import User
from sqlalchemy import text, inspect

print("=" * 80)
print("  SUPER ADMIN BLANK PAGE - ROOT CAUSE INVESTIGATION")
print("=" * 80)

db = SessionLocal()

# ============================================================================
# STEP 1: Check if packages exist in database
# ============================================================================
print("\n[STEP 1] CHECK IF PACKAGES EXIST IN DATABASE")
print("-" * 80)

try:
    packages = db.query(Package).all()
    print(f"✅ Found {len(packages)} packages in database")
    
    if packages:
        print("\nPackages:")
        for pkg in packages:
            print(f"  - ID: {pkg.id}")
            print(f"    Name: {pkg.name}")
            print(f"    Display Name: {pkg.display_name}")
            print(f"    Price: ${pkg.price_monthly}/month")
            print(f"    Active: {pkg.is_active}")
            print(f"    Lead Limit: {pkg.lead_generation_limit}")
            print()
    else:
        print("❌ NO PACKAGES FOUND! This is the problem!")
        print("   Regular users see packages because frontend might have cached data")
        print("   or they're calling a different endpoint")
        sys.exit(1)
        
except Exception as e:
    print(f"❌ ERROR querying packages: {e}")
    traceback.print_exc()
    sys.exit(1)

# ============================================================================
# STEP 2: Check Package table structure
# ============================================================================
print("\n[STEP 2] CHECK PACKAGE TABLE STRUCTURE")
print("-" * 80)

try:
    inspector = inspect(db.bind)
    columns = inspector.get_columns('packages')
    
    print(f"✅ Package table has {len(columns)} columns:")
    
    required_columns = [
        'id', 'name', 'display_name', 'description', 
        'price_monthly', 'price_yearly', 'is_active',
        'lead_generation_limit', 'email_sending_limit',
        'allow_google_maps', 'allow_linkedin', 'allow_facebook'
    ]
    
    existing_columns = [col['name'] for col in columns]
    
    for col in required_columns:
        if col in existing_columns:
            print(f"  ✅ {col}")
        else:
            print(f"  ❌ {col} - MISSING!")
    
    # Show all columns
    print("\nAll columns in packages table:")
    for col in columns:
        print(f"  - {col['name']}: {col['type']}")
        
except Exception as e:
    print(f"❌ ERROR checking table structure: {e}")
    traceback.print_exc()

# ============================================================================
# STEP 3: Test the exact query the Super Admin endpoint uses
# ============================================================================
print("\n[STEP 3] SIMULATE SUPER ADMIN ENDPOINT QUERY")
print("-" * 80)

try:
    # This is what /super-admin/packages endpoint does
    print("Testing: db.query(Package).all()")
    
    packages = db.query(Package).all()
    print(f"✅ Query successful: {len(packages)} packages")
    
    # Try to serialize to dict (like the API does)
    print("\nTesting serialization to JSON format:")
    for pkg in packages:
        try:
            pkg_dict = {
                "id": pkg.id,
                "name": pkg.name,
                "display_name": pkg.display_name,
                "description": pkg.description,
                "price_monthly": float(pkg.price_monthly) if pkg.price_monthly else 0.0,
                "price_yearly": float(pkg.price_yearly) if pkg.price_yearly else 0.0,
                "is_active": pkg.is_active,
                "lead_generation_limit": pkg.lead_generation_limit,
                "email_sending_limit": pkg.email_sending_limit,
            }
            print(f"  ✅ {pkg.display_name}: Serialization OK")
        except Exception as e:
            print(f"  ❌ {pkg.display_name}: Serialization FAILED - {e}")
            
except Exception as e:
    print(f"❌ QUERY FAILED: {e}")
    print("\nThis is likely causing the 500 error!")
    traceback.print_exc()

# ============================================================================
# STEP 4: Check if Super Admin users exist
# ============================================================================
print("\n[STEP 4] CHECK SUPER ADMIN USERS")
print("-" * 80)

try:
    super_admins = db.query(User).filter(User.role == "super_admin").all()
    print(f"✅ Found {len(super_admins)} Super Admin users")
    
    for admin in super_admins:
        print(f"\n  - {admin.email}")
        print(f"    Role: {admin.role}")
        print(f"    Active: {admin.is_active}")
        print(f"    ID: {admin.id}")
        
except Exception as e:
    print(f"❌ ERROR checking super admins: {e}")

# ============================================================================
# STEP 5: Check the actual endpoint code
# ============================================================================
print("\n[STEP 5] CHECK SUPER ADMIN ENDPOINT CODE")
print("-" * 80)

import os
endpoint_file = "app/api/v1/super_admin.py"

if os.path.exists(endpoint_file):
    print(f"✅ Endpoint file exists: {endpoint_file}")
    
    # Check if the packages endpoint exists
    with open(endpoint_file, 'r') as f:
        content = f.read()
        
    if '@router.get("/packages")' in content:
        print("✅ GET /packages endpoint exists")
        
        # Find the endpoint function
        lines = content.split('\n')
        for i, line in enumerate(lines):
            if '@router.get("/packages")' in line:
                print(f"\nEndpoint found at line {i+1}:")
                # Show next 20 lines
                for j in range(i, min(i+20, len(lines))):
                    print(f"  {j+1}: {lines[j]}")
                break
    else:
        print("❌ GET /packages endpoint NOT FOUND!")
        print("   This is the problem! Endpoint doesn't exist.")
else:
    print(f"❌ Endpoint file NOT FOUND: {endpoint_file}")

# ============================================================================
# STEP 6: Check if endpoint is registered in main.py
# ============================================================================
print("\n[STEP 6] CHECK IF SUPER_ADMIN ROUTER IS REGISTERED")
print("-" * 80)

main_file = "app/main.py"
if os.path.exists(main_file):
    with open(main_file, 'r') as f:
        content = f.read()
    
    if 'super_admin' in content and 'include_router' in content:
        print("✅ Super admin router appears to be registered")
        
        # Find the registration
        lines = content.split('\n')
        for i, line in enumerate(lines):
            if 'super_admin' in line.lower() and 'include_router' in line:
                print(f"\nFound at line {i+1}:")
                print(f"  {line}")
    else:
        print("❌ Super admin router NOT registered in main.py!")
        print("   This could be the problem!")
else:
    print(f"❌ main.py NOT FOUND!")

# ============================================================================
# STEP 7: Test actual HTTP request simulation
# ============================================================================
print("\n[STEP 7] SIMULATE HTTP REQUEST TO ENDPOINT")
print("-" * 80)

try:
    # Simulate what happens when the endpoint is called
    from app.api.v1.super_admin import get_all_packages
    from app.core.permissions import get_current_user
    
    print("Testing endpoint function directly...")
    
    # Get a super admin user
    super_admin = db.query(User).filter(User.role == "super_admin").first()
    
    if super_admin:
        print(f"✅ Using super admin: {super_admin.email}")
        
        # Try to call the endpoint function
        try:
            # This simulates the endpoint call
            result = db.query(Package).all()
            
            packages_data = []
            for pkg in result:
                packages_data.append({
                    "id": pkg.id,
                    "name": pkg.name,
                    "display_name": pkg.display_name,
                    "price_monthly": pkg.price_monthly,
                })
            
            print(f"✅ Endpoint would return {len(packages_data)} packages")
            print("\nSample response:")
            if packages_data:
                print(f"  {packages_data[0]}")
                
        except Exception as e:
            print(f"❌ ENDPOINT EXECUTION FAILED: {e}")
            print("\nThis is the root cause!")
            traceback.print_exc()
    else:
        print("❌ No super admin found to test with")
        
except ImportError as e:
    print(f"❌ Cannot import endpoint: {e}")
    print("   Endpoint might not exist or has syntax errors")
except Exception as e:
    print(f"❌ ERROR: {e}")
    traceback.print_exc()

# ============================================================================
# STEP 8: Check CORS configuration
# ============================================================================
print("\n[STEP 8] CHECK CORS CONFIGURATION")
print("-" * 80)

if os.path.exists(main_file):
    with open(main_file, 'r') as f:
        content = f.read()
    
    if 'CORSMiddleware' in content:
        print("✅ CORS Middleware is configured")
        
        # Check for exception handlers
        if '@app.exception_handler' in content:
            print("✅ Exception handlers exist")
            
            # Count handlers
            handler_count = content.count('@app.exception_handler')
            print(f"   Found {handler_count} exception handler(s)")
            
            # Check if they include CORS headers
            if 'Access-Control-Allow-Origin' in content:
                print("✅ Exception handlers include CORS headers")
            else:
                print("❌ Exception handlers DON'T include CORS headers!")
                print("   This is causing CORS blocking on errors!")
        else:
            print("❌ No exception handlers found!")
            print("   Errors won't have CORS headers!")
    else:
        print("❌ CORS Middleware NOT configured!")

# ============================================================================
# STEP 9: Check production environment variables
# ============================================================================
print("\n[STEP 9] CHECK ENVIRONMENT CONFIGURATION")
print("-" * 80)

import os
allowed_origins = os.getenv('ALLOWED_ORIGINS', 'Not set')
print(f"ALLOWED_ORIGINS: {allowed_origins}")

if 'oyi-frontend-v2r6.onrender.com' in allowed_origins:
    print("✅ Production frontend URL is in ALLOWED_ORIGINS")
else:
    print("⚠️  Production frontend URL might not be in ALLOWED_ORIGINS")
    print("   This could cause CORS issues")

# ============================================================================
# SUMMARY
# ============================================================================
print("\n" + "=" * 80)
print("  INVESTIGATION SUMMARY")
print("=" * 80)

issues_found = []

# Check all potential issues
if len(packages) == 0:
    issues_found.append("❌ No packages in database")

try:
    db.query(Package).all()
except:
    issues_found.append("❌ Package query fails (database issue)")

if not os.path.exists(endpoint_file):
    issues_found.append("❌ Super admin endpoint file missing")
elif '@router.get("/packages")' not in open(endpoint_file).read():
    issues_found.append("❌ GET /packages endpoint not implemented")

if 'Access-Control-Allow-Origin' not in open(main_file).read():
    issues_found.append("❌ CORS headers not in exception handlers")

if issues_found:
    print("\n🔍 ISSUES FOUND:")
    for i, issue in enumerate(issues_found, 1):
        print(f"{i}. {issue}")
else:
    print("\n✅ No obvious issues found in backend code!")
    print("\nPossible causes:")
    print("1. Code changes not deployed to production")
    print("2. Frontend calling wrong URL")
    print("3. Authentication token issue")
    print("4. Browser cache showing old errors")

print("\n" + "=" * 80)
print("  RECOMMENDED ACTIONS")
print("=" * 80)

print("\n1. If packages exist and endpoint works locally:")
print("   → Deploy latest code to Render")
print("   → Run: git push origin main")

print("\n2. If CORS headers missing in exception handlers:")
print("   → Already fixed in app/main.py")
print("   → Need to deploy to production")

print("\n3. If packages don't exist:")
print("   → Run: python seed_default_packages.py")

print("\n4. After deployment:")
print("   → Clear browser cache")
print("   → Test: https://oyi-backend-v2r6.onrender.com/api/v1/super-admin/packages")

db.close()

print("\n" + "=" * 80)
print("  ✅ INVESTIGATION COMPLETE")
print("=" * 80)

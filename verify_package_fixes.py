#!/usr/bin/env python3
"""
Verify Package Management Fixes
Checks that code changes are correctly implemented
"""

import os
import re

print("=" * 80)
print("🔍 VERIFYING PACKAGE MANAGEMENT FIXES")
print("=" * 80)

all_checks_passed = True

# ==============================================================================
# CHECK 1: Verify Fix #1 - Immediate State Update After Creation
# ==============================================================================
print("\n" + "=" * 80)
print("CHECK 1: Package Creation - Immediate State Update")
print("=" * 80)

try:
    with open('frontend/src/pages/PackageManagement.tsx', 'r') as f:
        content = f.read()
    
    # Check for the fix
    checks = [
        {
            'name': 'Parse JSON response',
            'pattern': r'const result = await response\.json\(\)',
            'required': True
        },
        {
            'name': 'Check result.package exists',
            'pattern': r'if \(result\.package\)',
            'required': True
        },
        {
            'name': 'Add to state immediately',
            'pattern': r'setPackages\(prev => \[\.\.\.prev, result\.package\]\)',
            'required': True
        },
        {
            'name': 'Comment explaining fix',
            'pattern': r'Add new package to state immediately',
            'required': False
        }
    ]
    
    all_found = True
    for check in checks:
        found = re.search(check['pattern'], content)
        
        if found:
            print(f"✅ PASS: {check['name']}")
        elif check['required']:
            print(f"❌ FAIL: {check['name']} - NOT FOUND")
            all_found = False
            all_checks_passed = False
        else:
            print(f"⚠️  OPTIONAL: {check['name']} - not found")
    
    if all_found:
        print("\n✅ PASS: Fix #1 correctly implemented")
    else:
        print("\n❌ FAIL: Fix #1 NOT correctly implemented")
        
except FileNotFoundError:
    print("❌ FAIL: PackageManagement.tsx not found")
    all_checks_passed = False
except Exception as e:
    print(f"❌ FAIL: Error checking file: {e}")
    all_checks_passed = False

# ==============================================================================
# CHECK 2: Verify Fix #2 - Fetch All Packages Including Archived
# ==============================================================================
print("\n" + "=" * 80)
print("CHECK 2: Archived Packages - Fetch with include_inactive=true")
print("=" * 80)

try:
    with open('frontend/src/pages/PackageManagement.tsx', 'r') as f:
        content = f.read()
    
    # Check for the fix
    checks = [
        {
            'name': 'include_inactive=true parameter',
            'pattern': r'include_inactive=true',
            'required': True
        },
        {
            'name': 'Full URL with parameter',
            'pattern': r'\$\{apiBaseUrl\}/api/v1/super-admin/packages\?include_inactive=true',
            'required': True
        },
        {
            'name': 'Comment explaining fix',
            'pattern': r'Fetch all packages including archived',
            'required': False
        }
    ]
    
    all_found = True
    for check in checks:
        found = re.search(check['pattern'], content)
        
        if found:
            print(f"✅ PASS: {check['name']}")
        elif check['required']:
            print(f"❌ FAIL: {check['name']} - NOT FOUND")
            all_found = False
            all_checks_passed = False
        else:
            print(f"⚠️  OPTIONAL: {check['name']} - not found")
    
    if all_found:
        print("\n✅ PASS: Fix #2 correctly implemented")
    else:
        print("\n❌ FAIL: Fix #2 NOT correctly implemented")
        
except FileNotFoundError:
    print("❌ FAIL: PackageManagement.tsx not found")
    all_checks_passed = False
except Exception as e:
    print(f"❌ FAIL: Error checking file: {e}")
    all_checks_passed = False

# ==============================================================================
# CHECK 3: Verify Frontend Filtering Logic (Should Already Exist)
# ==============================================================================
print("\n" + "=" * 80)
print("CHECK 3: Frontend Filtering Logic")
print("=" * 80)

try:
    with open('frontend/src/pages/PackageManagement.tsx', 'r') as f:
        content = f.read()
    
    # Check filtering logic
    if re.search(r'packages\.filter\(pkg => showArchived \|\| pkg\.is_active\)', content):
        print("✅ PASS: Frontend filtering logic present")
        print("   Formula: packages.filter(pkg => showArchived || pkg.is_active)")
        print("   Logic: Show all if showArchived=true, else only active")
    else:
        print("❌ FAIL: Frontend filtering logic not found")
        all_checks_passed = False
    
except FileNotFoundError:
    print("❌ FAIL: PackageManagement.tsx not found")
    all_checks_passed = False
except Exception as e:
    print(f"❌ FAIL: Error checking file: {e}")
    all_checks_passed = False

# ==============================================================================
# CHECK 4: Code Statistics
# ==============================================================================
print("\n" + "=" * 80)
print("CHECK 4: Code Statistics")
print("=" * 80)

try:
    with open('frontend/src/pages/PackageManagement.tsx', 'r') as f:
        content = f.read()
        lines = content.split('\n')
    
    print(f"📊 File Statistics:")
    print(f"   Total Lines: {len(lines)}")
    print(f"   Functions: {len(re.findall(r'const \w+ = async', content))}")
    print(f"   API Calls: {len(re.findall(r'fetch\(', content))}")
    print(f"   State Variables: {len(re.findall(r'useState', content))}")
    
    # Count specific patterns
    create_package_calls = len(re.findall(r'fetchPackages\(\)', content))
    print(f"   fetchPackages() calls: {create_package_calls}")
    
    if 'setPackages(prev => [...prev, result.package])' in content:
        print(f"   ✅ Immediate state update: PRESENT")
    else:
        print(f"   ❌ Immediate state update: MISSING")
        all_checks_passed = False
    
    if 'include_inactive=true' in content:
        print(f"   ✅ include_inactive parameter: PRESENT")
    else:
        print(f"   ❌ include_inactive parameter: MISSING")
        all_checks_passed = False
    
except FileNotFoundError:
    print("❌ FAIL: PackageManagement.tsx not found")
    all_checks_passed = False
except Exception as e:
    print(f"❌ FAIL: Error reading file: {e}")
    all_checks_passed = False

# ==============================================================================
# CHECK 5: Verify No Syntax Errors
# ==============================================================================
print("\n" + "=" * 80)
print("CHECK 5: Syntax Validation")
print("=" * 80)

try:
    with open('frontend/src/pages/PackageManagement.tsx', 'r') as f:
        content = f.read()
    
    # Basic syntax checks
    syntax_checks = [
        {'name': 'Matching braces', 'open': '{', 'close': '}'},
        {'name': 'Matching parentheses', 'open': '(', 'close': ')'},
        {'name': 'Matching brackets', 'open': '[', 'close': ']'},
    ]
    
    syntax_ok = True
    for check in syntax_checks:
        open_count = content.count(check['open'])
        close_count = content.count(check['close'])
        
        if open_count == close_count:
            print(f"✅ PASS: {check['name']} balanced ({open_count} pairs)")
        else:
            print(f"❌ FAIL: {check['name']} UNBALANCED (open: {open_count}, close: {close_count})")
            syntax_ok = False
            all_checks_passed = False
    
    if syntax_ok:
        print("\n✅ PASS: No obvious syntax errors")
    else:
        print("\n❌ FAIL: Syntax errors detected")
    
except Exception as e:
    print(f"❌ FAIL: Error checking syntax: {e}")
    all_checks_passed = False

# ==============================================================================
# FINAL SUMMARY
# ==============================================================================
print("\n" + "=" * 80)
print("📋 VERIFICATION SUMMARY")
print("=" * 80)

if all_checks_passed:
    print("\n🎉 ALL CHECKS PASSED! ✅\n")
    print("✅ Implementation Verified:")
    print("   1. ✅ Fix #1: Immediate state update after package creation")
    print("   2. ✅ Fix #2: Fetch all packages including archived")
    print("   3. ✅ Frontend filtering logic present")
    print("   4. ✅ Code statistics look good")
    print("   5. ✅ No syntax errors detected")
    
    print("\n🚀 READY TO TEST IN BROWSER!")
    print("\n📋 Next Steps:")
    print("   1. Start the frontend dev server:")
    print("      cd frontend")
    print("      npm run dev")
    print("   2. Open browser to http://localhost:5173")
    print("   3. Login as super admin")
    print("   4. Go to Package Management")
    print("   5. Test:")
    print("      - Create a new package")
    print("      - Verify it appears immediately")
    print("      - Archive a package")
    print("      - Click 'Show Archived'")
    print("      - Verify archived packages appear")
    
    print("\n📦 Or Deploy to Production:")
    print("   git add frontend/src/pages/PackageManagement.tsx")
    print("   git commit -m 'Fix: Package creation and archived visibility'")
    print("   git push origin main")
else:
    print("\n⚠️  SOME CHECKS FAILED ❌\n")
    print("❌ Review the output above for failures")
    print("\n🔧 Required Actions:")
    print("   1. Fix failing checks")
    print("   2. Re-run: python verify_package_fixes.py")
    print("   3. Test only after all checks pass")

print("\n" + "=" * 80)

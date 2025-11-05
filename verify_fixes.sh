#!/bin/bash

echo "================================================================================"
echo "  VERIFYING ALL FIXES"
echo "================================================================================"

# ============================================================================
# TEST 1: Check if super_admin.py uses to_dict()
# ============================================================================
echo ""
echo "[TEST 1] CHECK SUPER ADMIN ENDPOINT USES TO_DICT()"
echo "--------------------------------------------------------------------------------"

if grep -q "pkg.to_dict()" app/api/v1/super_admin.py; then
    echo "✅ PASS: Endpoint uses pkg.to_dict()"
else
    echo "❌ FAIL: Endpoint does NOT use pkg.to_dict()"
    exit 1
fi

# Check if old problematic code is removed
if grep -q "pkg.scraping_platforms" app/api/v1/super_admin.py; then
    echo "❌ FAIL: Old code 'pkg.scraping_platforms' still present!"
    echo "   This will cause AttributeError!"
    exit 1
else
    echo "✅ PASS: Old problematic code removed"
fi

# ============================================================================
# TEST 2: Check if Package model has to_dict()
# ============================================================================
echo ""
echo "[TEST 2] CHECK PACKAGE MODEL HAS TO_DICT()"
echo "--------------------------------------------------------------------------------"

if grep -q "def to_dict(self):" app/models/package.py; then
    echo "✅ PASS: Package.to_dict() method exists"
else
    echo "❌ FAIL: Package.to_dict() method MISSING!"
    exit 1
fi

# Check if to_dict builds scraping_platforms correctly
if grep -q '"scraping_platforms": {' app/models/package.py; then
    echo "✅ PASS: to_dict() builds scraping_platforms dict"
else
    echo "❌ FAIL: to_dict() doesn't build scraping_platforms!"
    exit 1
fi

# ============================================================================
# TEST 3: Check if duplicate router is removed
# ============================================================================
echo ""
echo "[TEST 3] CHECK DUPLICATE ROUTER REMOVED"
echo "--------------------------------------------------------------------------------"

if grep -q "^# api_router.include_router(packages.router" app/api/v1/api.py; then
    echo "✅ PASS: Duplicate packages.router is commented out"
elif grep -q "^api_router.include_router(packages.router" app/api/v1/api.py; then
    echo "❌ FAIL: Duplicate packages.router is still active!"
    exit 1
else
    echo "✅ PASS: packages.router line removed/commented"
fi

# ============================================================================
# TEST 4: Check CORS exception handlers
# ============================================================================
echo ""
echo "[TEST 4] CHECK CORS EXCEPTION HANDLERS"
echo "--------------------------------------------------------------------------------"

if grep -q "@app.exception_handler(Exception)" app/main.py; then
    echo "✅ PASS: General exception handler exists"
else
    echo "❌ FAIL: General exception handler MISSING!"
    exit 1
fi

if grep -q "Access-Control-Allow-Origin" app/main.py; then
    echo "✅ PASS: CORS headers in exception handlers"
else
    echo "❌ FAIL: CORS headers MISSING!"
    exit 1
fi

# ============================================================================
# TEST 5: Check syntax errors
# ============================================================================
echo ""
echo "[TEST 5] CHECK FOR SYNTAX ERRORS"
echo "--------------------------------------------------------------------------------"

if python -m py_compile app/api/v1/super_admin.py 2>/dev/null; then
    echo "✅ PASS: super_admin.py has no syntax errors"
else
    echo "❌ FAIL: super_admin.py has syntax errors!"
    python -m py_compile app/api/v1/super_admin.py
    exit 1
fi

if python -m py_compile app/models/package.py 2>/dev/null; then
    echo "✅ PASS: package.py has no syntax errors"
else
    echo "❌ FAIL: package.py has syntax errors!"
    python -m py_compile app/models/package.py
    exit 1
fi

# ============================================================================
# TEST 6: Show the fixed code
# ============================================================================
echo ""
echo "[TEST 6] SHOW FIXED CODE"
echo "--------------------------------------------------------------------------------"

echo "Super admin endpoint (lines around to_dict()):"
grep -A 3 -B 3 "pkg.to_dict()" app/api/v1/super_admin.py | head -10

# ============================================================================
# SUMMARY
# ============================================================================
echo ""
echo "================================================================================"
echo "  ALL TESTS PASSED! ✅"
echo "================================================================================"

echo ""
echo "Fixes verified:"
echo "  1. ✅ Super admin endpoint uses pkg.to_dict()"
echo "  2. ✅ Package model has to_dict() method"
echo "  3. ✅ Duplicate router removed"
echo "  4. ✅ CORS exception handlers present"
echo "  5. ✅ No syntax errors"

echo ""
echo "================================================================================"
echo "  FILES READY TO COMMIT"
echo "================================================================================"

echo ""
echo "Modified files:"
git status --short | grep "^ M"

echo ""
echo "================================================================================"
echo "  NEXT STEPS"
echo "================================================================================"

echo ""
echo "1. Commit the fixes:"
echo "   git add app/api/v1/super_admin.py app/api/v1/api.py app/main.py app/fix_quotas.py"
echo "   git commit -m \"Fix: Super admin packages endpoint 500 error"
echo ""
echo "   - Use Package.to_dict() instead of accessing non-existent attributes"
echo "   - Remove duplicate packages router"
echo "   - Add CORS headers to exception handlers"
echo "   - Add quota fix script\""
echo "   git push origin main"
echo ""
echo "2. After deployment, fix frontend environment variable:"
echo "   Render Dashboard → oyi-frontend-v2r6 → Environment"
echo "   VITE_API_URL = https://oyi-backend-v2r6.onrender.com (remove /api/v1)"
echo ""
echo "3. Fix user quotas on Render Shell:"
echo "   python app/fix_quotas.py"
echo ""
echo "4. Test:"
echo "   - Super Admin Package Management should show packages"
echo "   - User quota should show 500 instead of 0"
echo ""
echo "================================================================================"

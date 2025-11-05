#!/bin/bash

echo "================================================================================"
echo "  TESTING FIXES BEFORE DEPLOYMENT"
echo "================================================================================"

# ============================================================================
# TEST 1: Check if duplicate router is removed
# ============================================================================
echo ""
echo "[TEST 1] CHECK IF DUPLICATE ROUTER IS REMOVED"
echo "--------------------------------------------------------------------------------"

if grep -q "^api_router.include_router(packages.router" app/api/v1/api.py; then
    echo "❌ FAIL: packages.router is still active!"
    echo "   Line found:"
    grep -n "^api_router.include_router(packages.router" app/api/v1/api.py
    exit 1
elif grep -q "^# api_router.include_router(packages.router" app/api/v1/api.py; then
    echo "✅ PASS: packages.router is commented out"
else
    echo "⚠️  WARNING: packages.router line not found"
fi

# ============================================================================
# TEST 2: Check if CORS exception handlers exist
# ============================================================================
echo ""
echo "[TEST 2] CHECK IF CORS EXCEPTION HANDLERS EXIST"
echo "--------------------------------------------------------------------------------"

if grep -q "@app.exception_handler(Exception)" app/main.py; then
    echo "✅ PASS: General exception handler exists"
else
    echo "❌ FAIL: General exception handler missing!"
    exit 1
fi

if grep -q "Access-Control-Allow-Origin" app/main.py; then
    echo "✅ PASS: CORS headers in exception handlers"
else
    echo "❌ FAIL: CORS headers missing in exception handlers!"
    exit 1
fi

# ============================================================================
# TEST 3: Check if super_admin.router has packages endpoints
# ============================================================================
echo ""
echo "[TEST 3] CHECK IF SUPER_ADMIN.PY HAS PACKAGES ENDPOINTS"
echo "--------------------------------------------------------------------------------"

if grep -q '@router.get("/packages")' app/api/v1/super_admin.py; then
    echo "✅ PASS: GET /packages endpoint exists in super_admin.py"
else
    echo "❌ FAIL: GET /packages endpoint missing in super_admin.py!"
    exit 1
fi

if grep -q '@router.post("/packages")' app/api/v1/super_admin.py; then
    echo "✅ PASS: POST /packages endpoint exists in super_admin.py"
else
    echo "❌ FAIL: POST /packages endpoint missing in super_admin.py!"
    exit 1
fi

# ============================================================================
# TEST 4: Verify no syntax errors
# ============================================================================
echo ""
echo "[TEST 4] CHECK FOR PYTHON SYNTAX ERRORS"
echo "--------------------------------------------------------------------------------"

if python -m py_compile app/main.py 2>/dev/null; then
    echo "✅ PASS: app/main.py has no syntax errors"
else
    echo "❌ FAIL: app/main.py has syntax errors!"
    python -m py_compile app/main.py
    exit 1
fi

if python -m py_compile app/api/v1/api.py 2>/dev/null; then
    echo "✅ PASS: app/api/v1/api.py has no syntax errors"
else
    echo "❌ FAIL: app/api/v1/api.py has syntax errors!"
    python -m py_compile app/api/v1/api.py
    exit 1
fi

if python -m py_compile app/api/v1/super_admin.py 2>/dev/null; then
    echo "✅ PASS: app/api/v1/super_admin.py has no syntax errors"
else
    echo "❌ FAIL: app/api/v1/super_admin.py has syntax errors!"
    python -m py_compile app/api/v1/super_admin.py
    exit 1
fi

# ============================================================================
# TEST 5: Check git status
# ============================================================================
echo ""
echo "[TEST 5] CHECK GIT STATUS"
echo "--------------------------------------------------------------------------------"

echo "Modified files:"
git status --short | grep "^ M"

echo ""
echo "Files ready to commit:"
if git diff --name-only | grep -q "app/main.py"; then
    echo "  ✅ app/main.py (CORS fixes)"
fi

if git diff --name-only | grep -q "app/api/v1/api.py"; then
    echo "  ✅ app/api/v1/api.py (router fix)"
fi

# ============================================================================
# SUMMARY
# ============================================================================
echo ""
echo "================================================================================"
echo "  TEST SUMMARY"
echo "================================================================================"

echo ""
echo "✅ All tests passed!"
echo ""
echo "Changes ready to commit:"
echo "  1. app/main.py - CORS exception handlers"
echo "  2. app/api/v1/api.py - Removed duplicate router"
echo ""
echo "Next steps:"
echo "  1. Start local server: uvicorn app.main:app --reload"
echo "  2. Test endpoint: curl http://localhost:8000/api/v1/super-admin/packages"
echo "  3. If working, commit: git add app/main.py app/api/v1/api.py"
echo "  4. Push: git push origin main"
echo ""
echo "================================================================================"

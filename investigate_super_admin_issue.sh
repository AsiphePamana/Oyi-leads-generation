#!/bin/bash

echo "================================================================================"
echo "  SUPER ADMIN BLANK PAGE - STEP-BY-STEP INVESTIGATION"
echo "================================================================================"

# ============================================================================
# STEP 1: Check if super admin endpoint exists
# ============================================================================
echo ""
echo "[STEP 1] CHECK IF SUPER ADMIN PACKAGES ENDPOINT EXISTS"
echo "--------------------------------------------------------------------------------"

if [ -f "app/api/v1/super_admin.py" ]; then
    echo "✅ Super admin endpoint file exists"
    
    if grep -q '@router.get("/packages")' app/api/v1/super_admin.py; then
        echo "✅ GET /packages endpoint found"
        
        echo ""
        echo "Endpoint code:"
        grep -A 15 '@router.get("/packages")' app/api/v1/super_admin.py | head -20
    else
        echo "❌ GET /packages endpoint NOT FOUND!"
        echo "   This is the problem! Endpoint doesn't exist."
    fi
else
    echo "❌ Super admin endpoint file NOT FOUND!"
fi

# ============================================================================
# STEP 2: Check if router is registered in main.py
# ============================================================================
echo ""
echo "[STEP 2] CHECK IF SUPER ADMIN ROUTER IS REGISTERED IN MAIN.PY"
echo "--------------------------------------------------------------------------------"

if [ -f "app/main.py" ]; then
    echo "✅ main.py exists"
    
    if grep -q "super_admin" app/main.py && grep -q "include_router" app/main.py; then
        echo "✅ Super admin router appears to be registered"
        
        echo ""
        echo "Router registration:"
        grep -n "super_admin" app/main.py | grep "include_router"
    else
        echo "❌ Super admin router NOT registered!"
        echo "   This is the problem!"
    fi
else
    echo "❌ main.py NOT FOUND!"
fi

# ============================================================================
# STEP 3: Check CORS configuration
# ============================================================================
echo ""
echo "[STEP 3] CHECK CORS CONFIGURATION"
echo "--------------------------------------------------------------------------------"

if grep -q "CORSMiddleware" app/main.py; then
    echo "✅ CORS Middleware is configured"
    
    if grep -q "@app.exception_handler" app/main.py; then
        echo "✅ Exception handlers exist"
        
        handler_count=$(grep -c "@app.exception_handler" app/main.py)
        echo "   Found $handler_count exception handler(s)"
        
        if grep -q "Access-Control-Allow-Origin" app/main.py; then
            echo "✅ Exception handlers include CORS headers"
        else
            echo "❌ Exception handlers DON'T include CORS headers!"
            echo "   This causes CORS blocking on errors!"
        fi
    else
        echo "❌ No exception handlers found!"
        echo "   Errors won't have CORS headers!"
    fi
else
    echo "❌ CORS Middleware NOT configured!"
fi

# ============================================================================
# STEP 4: Check if packages are seeded
# ============================================================================
echo ""
echo "[STEP 4] CHECK IF PACKAGE SEEDING IS CONFIGURED"
echo "--------------------------------------------------------------------------------"

if [ -f "seed_default_packages.py" ]; then
    echo "✅ Package seeding script exists"
    
    if grep -q "seed_packages" app/main.py; then
        echo "✅ Package seeding is called on startup"
    else
        echo "⚠️  Package seeding might not be called on startup"
    fi
else
    echo "⚠️  Package seeding script not found"
fi

# ============================================================================
# STEP 5: Check recent git commits
# ============================================================================
echo ""
echo "[STEP 5] CHECK RECENT GIT COMMITS"
echo "--------------------------------------------------------------------------------"

echo "Last 5 commits:"
git log --oneline -5

echo ""
echo "Latest commit details:"
git log -1 --stat

# ============================================================================
# STEP 6: Check if changes are pushed to remote
# ============================================================================
echo ""
echo "[STEP 6] CHECK IF LOCAL CHANGES ARE PUSHED"
echo "--------------------------------------------------------------------------------"

# Check if there are unpushed commits
unpushed=$(git log origin/main..HEAD --oneline | wc -l)

if [ "$unpushed" -eq 0 ]; then
    echo "✅ All commits are pushed to remote"
else
    echo "⚠️  You have $unpushed unpushed commit(s)"
    echo ""
    echo "Unpushed commits:"
    git log origin/main..HEAD --oneline
fi

# Check for uncommitted changes
if git diff --quiet && git diff --cached --quiet; then
    echo "✅ No uncommitted changes"
else
    echo "⚠️  You have uncommitted changes:"
    git status --short
fi

# ============================================================================
# STEP 7: Compare local vs production code
# ============================================================================
echo ""
echo "[STEP 7] CHECK WHAT'S DIFFERENT BETWEEN LOCAL AND PRODUCTION"
echo "--------------------------------------------------------------------------------"

echo "Files modified since last push:"
git diff --name-only origin/main HEAD

if [ -z "$(git diff --name-only origin/main HEAD)" ]; then
    echo "✅ Local code matches remote (production should have latest)"
else
    echo "⚠️  Local has changes not on remote"
fi

# ============================================================================
# STEP 8: Check environment file
# ============================================================================
echo ""
echo "[STEP 8] CHECK ENVIRONMENT CONFIGURATION"
echo "--------------------------------------------------------------------------------"

if [ -f ".env.example" ]; then
    echo "✅ .env.example exists"
    
    echo ""
    echo "ALLOWED_ORIGINS configuration:"
    grep "ALLOWED_ORIGINS" .env.example
else
    echo "⚠️  .env.example not found"
fi

# ============================================================================
# STEP 9: Test endpoint structure
# ============================================================================
echo ""
echo "[STEP 9] ANALYZE SUPER ADMIN ENDPOINT STRUCTURE"
echo "--------------------------------------------------------------------------------"

if [ -f "app/api/v1/super_admin.py" ]; then
    echo "Endpoints defined in super_admin.py:"
    grep -n "@router\." app/api/v1/super_admin.py | head -20
    
    echo ""
    echo "Total endpoints: $(grep -c '@router\.' app/api/v1/super_admin.py)"
fi

# ============================================================================
# STEP 10: Check frontend API calls
# ============================================================================
echo ""
echo "[STEP 10] CHECK FRONTEND PACKAGE MANAGEMENT COMPONENT"
echo "--------------------------------------------------------------------------------"

if [ -f "frontend/src/pages/PackageManagement.tsx" ]; then
    echo "✅ PackageManagement.tsx exists"
    
    echo ""
    echo "API endpoint being called:"
    grep -n "super-admin/packages" frontend/src/pages/PackageManagement.tsx | head -5
else
    echo "⚠️  PackageManagement.tsx not found"
fi

# ============================================================================
# SUMMARY
# ============================================================================
echo ""
echo "================================================================================"
echo "  INVESTIGATION SUMMARY"
echo "================================================================================"

echo ""
echo "🔍 KEY FINDINGS:"

# Check 1: Endpoint exists
if grep -q '@router.get("/packages")' app/api/v1/super_admin.py 2>/dev/null; then
    echo "✅ Super admin packages endpoint EXISTS in code"
else
    echo "❌ Super admin packages endpoint MISSING in code"
fi

# Check 2: CORS headers
if grep -q "Access-Control-Allow-Origin" app/main.py 2>/dev/null; then
    echo "✅ CORS headers in exception handlers"
else
    echo "❌ CORS headers MISSING in exception handlers"
fi

# Check 3: Pushed to remote
unpushed=$(git log origin/main..HEAD --oneline 2>/dev/null | wc -l)
if [ "$unpushed" -eq 0 ]; then
    echo "✅ All changes pushed to remote"
else
    echo "⚠️  $unpushed commit(s) not pushed to remote"
fi

echo ""
echo "================================================================================"
echo "  ROOT CAUSE ANALYSIS"
echo "================================================================================"

echo ""
echo "Based on the investigation, the issue is likely:"
echo ""

# Determine most likely cause
if ! grep -q '@router.get("/packages")' app/api/v1/super_admin.py 2>/dev/null; then
    echo "❌ PRIMARY ISSUE: Super admin packages endpoint doesn't exist"
    echo "   Solution: Add the endpoint to app/api/v1/super_admin.py"
elif ! grep -q "Access-Control-Allow-Origin" app/main.py 2>/dev/null; then
    echo "❌ PRIMARY ISSUE: CORS headers missing in error responses"
    echo "   Solution: Add exception handlers with CORS headers to app/main.py"
elif [ "$unpushed" -gt 0 ]; then
    echo "⚠️  PRIMARY ISSUE: Changes not pushed to GitHub/Render"
    echo "   Solution: Run 'git push origin main'"
else
    echo "⚠️  PRIMARY ISSUE: Changes pushed but not deployed on Render"
    echo "   Solution: Check Render dashboard and trigger manual deploy if needed"
fi

echo ""
echo "================================================================================"
echo "  RECOMMENDED ACTIONS"
echo "================================================================================"

echo ""
echo "1. If endpoint exists but not deployed:"
echo "   → git push origin main"
echo "   → Wait for Render auto-deploy (2-3 minutes)"
echo ""
echo "2. If CORS headers missing:"
echo "   → Already fixed in local code"
echo "   → Need to deploy to production"
echo ""
echo "3. After deployment:"
echo "   → Clear browser cache (Ctrl+Shift+Delete)"
echo "   → Test: https://oyi-frontend-v2r6.onrender.com/super-admin/packages"
echo ""
echo "4. To test endpoint directly:"
echo "   → curl -H \"Authorization: Bearer <token>\" \\"
echo "     https://oyi-backend-v2r6.onrender.com/api/v1/super-admin/packages"

echo ""
echo "================================================================================"
echo "  ✅ INVESTIGATION COMPLETE"
echo "================================================================================"

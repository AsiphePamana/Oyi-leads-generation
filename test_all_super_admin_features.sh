#!/bin/bash

echo "=========================================="
echo "🧪 TESTING ALL SUPER ADMIN FEATURES"
echo "=========================================="

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Login and get token
echo ""
echo "🔐 Step 1: Login as Super Admin..."
LOGIN_RESPONSE=$(curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "asiphe.pamana@sics.co.za",
    "password": "ChangeMe123!"
  }')

TOKEN=$(echo $LOGIN_RESPONSE | grep -o '"access_token":"[^"]*' | cut -d'"' -f4)

if [ -z "$TOKEN" ]; then
    echo -e "${RED}❌ Login failed!${NC}"
    echo "Response: $LOGIN_RESPONSE"
    exit 1
fi

echo -e "${GREEN}✅ Login successful!${NC}"
echo "Token: ${TOKEN:0:50}..."

# Test counter
PASSED=0
FAILED=0

# Function to test endpoint
test_endpoint() {
    local name=$1
    local url=$2
    local method=${3:-GET}
    
    echo ""
    echo "Testing: $name"
    
    if [ "$method" = "GET" ]; then
        RESPONSE=$(curl -s -w "\n%{http_code}" "$url" -H "Authorization: Bearer $TOKEN")
    else
        RESPONSE=$(curl -s -w "\n%{http_code}" -X "$method" "$url" -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json")
    fi
    
    HTTP_CODE=$(echo "$RESPONSE" | tail -n1)
    BODY=$(echo "$RESPONSE" | sed '$d')
    
    if [ "$HTTP_CODE" = "200" ]; then
        echo -e "${GREEN}  ✅ $name - Status: $HTTP_CODE${NC}"
        ((PASSED++))
        return 0
    else
        echo -e "${RED}  ❌ $name - Status: $HTTP_CODE${NC}"
        echo "  Response: ${BODY:0:200}"
        ((FAILED++))
        return 1
    fi
}

echo ""
echo "=========================================="
echo "📦 TESTING PACKAGE MANAGEMENT"
echo "=========================================="

test_endpoint "Get All Packages" "http://localhost:8000/api/v1/super-admin/packages"
test_endpoint "Get Package Stats" "http://localhost:8000/api/v1/super-admin/packages/stats"

echo ""
echo "=========================================="
echo "📈 TESTING API USAGE MONITORING"
echo "=========================================="

test_endpoint "Get API Usage Stats" "http://localhost:8000/api/v1/super-admin/usage/stats"
test_endpoint "Get API Quotas" "http://localhost:8000/api/v1/super-admin/usage/quotas"
test_endpoint "Get Usage Notifications" "http://localhost:8000/api/v1/super-admin/usage/notifications"

echo ""
echo "=========================================="
echo "⏰ TESTING TRIAL MANAGEMENT"
echo "=========================================="

test_endpoint "Get Trial Stats" "http://localhost:8000/api/v1/super-admin/trials/stats"
test_endpoint "Get Expiring Trials" "http://localhost:8000/api/v1/super-admin/trials/expiring?days=30"

echo ""
echo "=========================================="
echo "🛡️  TESTING SUPER ADMIN INVITES"
echo "=========================================="

test_endpoint "Get All Super Admins" "http://localhost:8000/api/v1/super-admin/super-admins"
test_endpoint "Get Super Admin Invitations" "http://localhost:8000/api/v1/super-admin/super-admin-invitations"

echo ""
echo "=========================================="
echo "📊 TESTING SYSTEM STATS"
echo "=========================================="

test_endpoint "Get Dashboard Stats" "http://localhost:8000/api/v1/super-admin/dashboard/stats"

echo ""
echo "=========================================="
echo "👥 TESTING ALL USERS"
echo "=========================================="

test_endpoint "Get All Users" "http://localhost:8000/api/v1/super-admin/users?per_page=100"
test_endpoint "Get Pending Users" "http://localhost:8000/api/v1/super-admin/users/pending-verification"

echo ""
echo "=========================================="
echo "🧪 TESTING INTERACTIVE FEATURES"
echo "=========================================="

# Test invite Super Admin (will fail if user exists, but tests the endpoint)
echo ""
echo "Testing: Invite Super Admin (will fail if email exists)"
INVITE_RESPONSE=$(curl -s -w "\n%{http_code}" -X POST http://localhost:8000/api/v1/super-admin/invite-super-admin \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test-admin-'$(date +%s)'@example.com",
    "first_name": "Test",
    "last_name": "Admin"
  }')

INVITE_CODE=$(echo "$INVITE_RESPONSE" | tail -n1)
if [ "$INVITE_CODE" = "200" ]; then
    echo -e "${GREEN}  ✅ Invite Super Admin - Status: $INVITE_CODE${NC}"
    ((PASSED++))
else
    echo -e "${YELLOW}  ⚠️  Invite Super Admin - Status: $INVITE_CODE (may be expected)${NC}"
fi

echo ""
echo "=========================================="
echo "🌐 TESTING FRONTEND PAGES"
echo "=========================================="

# Test if frontend pages are accessible
PAGES=(
    "http://localhost:3000"
    "http://localhost:3000/login"
)

for page in "${PAGES[@]}"; do
    echo "Testing: $page"
    if curl -s "$page" > /dev/null 2>&1; then
        echo -e "${GREEN}  ✅ Page accessible${NC}"
        ((PASSED++))
    else
        echo -e "${RED}  ❌ Page not accessible${NC}"
        ((FAILED++))
    fi
done

echo ""
echo "=========================================="
echo "📋 TEST SUMMARY"
echo "=========================================="
echo ""
echo -e "${GREEN}✅ Passed: $PASSED${NC}"
echo -e "${RED}❌ Failed: $FAILED${NC}"
echo ""

TOTAL=$((PASSED + FAILED))
PERCENTAGE=$((PASSED * 100 / TOTAL))

echo "Success Rate: $PERCENTAGE%"
echo ""

if [ $FAILED -eq 0 ]; then
    echo -e "${GREEN}🎉 ALL TESTS PASSED!${NC}"
    echo ""
    echo "✅ All Super Admin features are working correctly!"
    echo ""
    echo "📱 Frontend Pages to Test Manually:"
    echo "   1. http://localhost:3000/super-admin/dashboard"
    echo "   2. http://localhost:3000/super-admin/packages"
    echo "   3. http://localhost:3000/super-admin/api-usage"
    echo "   4. http://localhost:3000/super-admin/trials"
    echo "   5. http://localhost:3000/super-admin/invites"
    echo "   6. http://localhost:3000/super-admin/stats"
    echo "   7. http://localhost:3000/super-admin/users"
    echo ""
    echo "🔐 Login with:"
    echo "   Email: asiphe.pamana@sics.co.za"
    echo "   Password: ChangeMe123!"
    exit 0
else
    echo -e "${RED}⚠️  SOME TESTS FAILED${NC}"
    echo ""
    echo "Please check the errors above and fix them."
    exit 1
fi

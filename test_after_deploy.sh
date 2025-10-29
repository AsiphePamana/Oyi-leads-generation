#!/bin/bash

echo "=========================================="
echo "🧪 TESTING AFTER DEPLOYMENT"
echo "=========================================="
echo ""
echo "⏳ Waiting 30 seconds for Render deployment..."
sleep 30
echo ""

BACKEND_URL="https://oyi-backend-v2r6.onrender.com"

echo "Test 1: Public packages endpoint (NEW FIX)..."
RESPONSE=$(curl -s $BACKEND_URL/api/v1/packages/public/packages)
if echo "$RESPONSE" | grep -q "packages"; then
    echo "✅ PUBLIC PACKAGES ENDPOINT WORKS!"
    PACKAGE_COUNT=$(echo $RESPONSE | jq -r '.count // "N/A"')
    echo "   📦 Found $PACKAGE_COUNT packages"
else
    echo "❌ Still not working"
    echo "   Response: $RESPONSE"
    echo ""
    echo "📋 Troubleshooting:"
    echo "   1. Check Render Dashboard - is deployment complete?"
    echo "   2. Check Render logs for errors"
    echo "   3. Try again in 1-2 minutes"
fi
echo ""

echo "Test 2: Signup (no token)..."
TEST_EMAIL="test-$(date +%s)@example.com"
SIGNUP_RESPONSE=$(curl -s -X POST $BACKEND_URL/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d "{
    \"first_name\": \"Test\",
    \"last_name\": \"User\",
    \"email\": \"$TEST_EMAIL\",
    \"password\": \"TestPassword123\"
  }")

if echo "$SIGNUP_RESPONSE" | grep -q "is_email_verified"; then
    HAS_TOKEN=$(echo "$SIGNUP_RESPONSE" | grep -c "access_token")
    if [ "$HAS_TOKEN" -eq 0 ]; then
        echo "✅ Signup works correctly"
    else
        echo "❌ Signup returns token (shouldn't)"
    fi
fi
echo ""

echo "Test 3: Login blocks unverified..."
LOGIN_RESPONSE=$(curl -s -X POST $BACKEND_URL/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d "{
    \"email\": \"$TEST_EMAIL\",
    \"password\": \"TestPassword123\"
  }")

if echo "$LOGIN_RESPONSE" | grep -q "verify your email"; then
    echo "✅ Login blocks unverified users"
fi
echo ""

echo "=========================================="
echo "📊 DEPLOYMENT TEST COMPLETE"
echo "=========================================="
echo ""
echo "If public packages still shows ❌:"
echo "  → Wait 1-2 more minutes"
echo "  → Check Render Dashboard"
echo "  → Run this script again"
echo ""

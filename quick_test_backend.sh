#!/bin/bash

echo "=========================================="
echo "🧪 QUICK BACKEND TESTS"
echo "=========================================="
echo ""

BACKEND_URL="https://oyi-backend-v2r6.onrender.com"

echo "Test 1: Check if backend is running..."
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" $BACKEND_URL/docs)
if [ "$HTTP_CODE" -eq 200 ]; then
    echo "✅ Backend is running (HTTP $HTTP_CODE)"
else
    echo "❌ Backend not accessible (HTTP $HTTP_CODE)"
fi
echo ""

echo "Test 2: Check public packages endpoint..."
RESPONSE=$(curl -s $BACKEND_URL/api/v1/packages/public/packages)
if echo "$RESPONSE" | grep -q "packages"; then
    echo "✅ Public packages endpoint works"
    echo "   Response: $(echo $RESPONSE | jq -r '.count // "N/A"') packages found"
else
    echo "❌ Public packages endpoint failed"
    echo "   Response: $RESPONSE"
fi
echo ""

echo "Test 3: Test signup endpoint (returns no token)..."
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
        echo "✅ Signup works and returns NO access token (correct)"
        echo "   User: $TEST_EMAIL"
        echo "   Email verified: $(echo $SIGNUP_RESPONSE | jq -r '.is_email_verified')"
    else
        echo "❌ Signup returns access token (should not!)"
    fi
else
    echo "❌ Signup failed"
    echo "   Response: $SIGNUP_RESPONSE"
fi
echo ""

echo "Test 4: Test login blocks unverified user..."
LOGIN_RESPONSE=$(curl -s -X POST $BACKEND_URL/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d "{
    \"email\": \"$TEST_EMAIL\",
    \"password\": \"TestPassword123\"
  }")

if echo "$LOGIN_RESPONSE" | grep -q "verify your email"; then
    echo "✅ Login correctly blocks unverified user (403)"
else
    echo "❌ Login should block unverified user"
    echo "   Response: $LOGIN_RESPONSE"
fi
echo ""

echo "=========================================="
echo "📊 TEST SUMMARY"
echo "=========================================="
echo ""
echo "Next Steps:"
echo "1. Check all ✅ marks above"
echo "2. If all pass, backend is ready"
echo "3. Test frontend with TEST_EVERYTHING.md"
echo "4. Deploy and test complete flow"
echo ""

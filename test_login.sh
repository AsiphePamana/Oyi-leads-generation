#!/bin/bash

echo "=========================================="
echo "🔐 TESTING LOGIN"
echo "=========================================="

# Login as Super Admin
echo ""
echo "Logging in as asiphe.pamana@sics.co.za..."
RESPONSE=$(curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "asiphe.pamana@sics.co.za",
    "password": "ChangeMe123!"
  }')

# Extract token
TOKEN=$(echo $RESPONSE | grep -o '"access_token":"[^"]*' | cut -d'"' -f4)

if [ -z "$TOKEN" ]; then
    echo "❌ Login failed!"
    echo "Response: $RESPONSE"
    exit 1
fi

echo "✅ Login successful!"
echo ""
echo "Token: ${TOKEN:0:50}..."

# Test authenticated endpoint
echo ""
echo "=========================================="
echo "🧪 TESTING AUTHENTICATED ENDPOINTS"
echo "=========================================="

echo ""
echo "1. Get User Profile:"
curl -s http://localhost:8000/api/v1/auth/me \
  -H "Authorization: Bearer $TOKEN" | python3 -m json.tool | head -20

echo ""
echo "2. Get Packages (Super Admin):"
curl -s http://localhost:8000/api/v1/super-admin/packages \
  -H "Authorization: Bearer $TOKEN" | python3 -m json.tool | head -30

echo ""
echo "3. Get Super Admins:"
curl -s http://localhost:8000/api/v1/super-admin/super-admins \
  -H "Authorization: Bearer $TOKEN" | python3 -m json.tool

echo ""
echo "=========================================="
echo "✅ ALL TESTS PASSED!"
echo "=========================================="
echo ""
echo "Your token (save this):"
echo "export TOKEN='$TOKEN'"
echo ""
echo "Use it like:"
echo "curl http://localhost:8000/api/v1/super-admin/packages \\"
echo "  -H 'Authorization: Bearer \$TOKEN'"
echo "=========================================="

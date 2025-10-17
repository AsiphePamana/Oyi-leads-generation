#!/bin/bash

echo "Testing Super Admin Invitation with detailed error..."

# Login
TOKEN=$(curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "asiphe.pamana@sics.co.za", "password": "ChangeMe123!"}' | grep -o '"access_token":"[^"]*' | cut -d'"' -f4)

echo "Token: ${TOKEN:0:50}..."
echo ""

# Send invitation with verbose output
echo "Sending invitation..."
curl -v -X POST http://localhost:8000/api/v1/super-admin/invite-super-admin \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test-debug-'$(date +%s)'@example.com",
    "first_name": "Test",
    "last_name": "Debug"
  }' 2>&1 | tail -20

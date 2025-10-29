#!/bin/bash

echo "🧪 Testing Registration Endpoint"
echo "================================"
echo ""

# Test registration endpoint
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test-'$(date +%s)'@test.com",
    "password": "TestPassword123!",
    "first_name": "Test",
    "last_name": "User",
    "company_name": "Test Company"
  }' \
  -v 2>&1 | head -100

echo ""
echo "================================"
echo "If you see 'CORS' errors above, backend CORS needs fixing"
echo "If you see 200/201 response, registration works!"

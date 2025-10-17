#!/bin/bash

# Diagnose Login Issue

echo "🔍 Diagnosing Login Issue..."
echo ""

cd "$(dirname "$0")"
source venv/bin/activate

echo "1️⃣ Testing backend health..."
curl -s http://localhost:8000/health | python -m json.tool
echo ""

echo "2️⃣ Testing login endpoint with test credentials..."
response=$(curl -s -w "\n%{http_code}" -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"support@sics.co.za","password":"testpassword"}')

http_code=$(echo "$response" | tail -n1)
body=$(echo "$response" | head -n-1)

echo "HTTP Status: $http_code"
echo "Response: $body"
echo ""

if [ "$http_code" = "200" ]; then
    echo "✅ Login successful!"
elif [ "$http_code" = "401" ]; then
    echo "❌ Unauthorized - Wrong email or password"
elif [ "$http_code" = "500" ]; then
    echo "❌ Server error - Check backend logs"
    echo ""
    echo "3️⃣ Checking if user exists in database..."
    python test_login.py
fi

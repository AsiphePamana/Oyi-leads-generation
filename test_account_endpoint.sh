#!/bin/bash

# Test Account Settings Endpoint

echo "🧪 Testing Account Settings Endpoint"
echo "======================================"
echo ""

# Get token from localStorage (you'll need to paste this)
echo "📝 To test, you need your access token:"
echo "   1. Open browser console (F12)"
echo "   2. Type: localStorage.getItem('access_token')"
echo "   3. Copy the token"
echo ""

read -p "Paste your access token here: " TOKEN

if [ -z "$TOKEN" ]; then
    echo "❌ No token provided"
    exit 1
fi

echo ""
echo "🔍 Testing endpoint..."
echo ""

# Test the endpoint
response=$(curl -s -w "\n%{http_code}" http://localhost:8000/api/v1/settings/account \
  -H "Authorization: Bearer $TOKEN")

http_code=$(echo "$response" | tail -n1)
body=$(echo "$response" | head -n-1)

echo "HTTP Status: $http_code"
echo ""

if [ "$http_code" = "200" ]; then
    echo "✅ Success! Account data:"
    echo "$body" | python3 -m json.tool 2>/dev/null || echo "$body"
else
    echo "❌ Error:"
    echo "$body"
fi

echo ""
echo "======================================"

#!/bin/bash

echo "🧪 TESTING CORS CONFIGURATION"
echo "================================"

# Test 1: OPTIONS Request (Preflight)
echo ""
echo "1. Testing OPTIONS Request (Preflight)..."
echo "-------------------------------------------"
curl -X OPTIONS http://localhost:8000/api/v1/auth/login \
  -H "Origin: http://localhost:3000" \
  -H "Access-Control-Request-Method: POST" \
  -H "Access-Control-Request-Headers: Content-Type" \
  -i 2>/dev/null | grep -i "access-control"

# Test 2: POST Request with Origin
echo ""
echo "2. Testing POST Request with Origin..."
echo "-------------------------------------------"
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -H "Origin: http://localhost:3000" \
  -d '{"email":"test@test.com","password":"test123"}' \
  -i 2>/dev/null | grep -i "access-control"

# Test 3: Health Check
echo ""
echo "3. Testing Health Endpoint..."
echo "-------------------------------------------"
curl -s http://localhost:8000/health | python3 -m json.tool

echo ""
echo "================================"
echo "✅ CORS TEST COMPLETE"
echo ""
echo "Expected CORS Headers:"
echo "  - access-control-allow-origin: *"
echo "  - access-control-allow-credentials: true"
echo "  - access-control-allow-methods: *"
echo "  - access-control-allow-headers: *"
echo ""
echo "If you see these headers above, CORS is working! ✅"
echo "================================"

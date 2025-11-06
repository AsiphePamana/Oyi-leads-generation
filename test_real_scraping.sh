#!/bin/bash
# Test Real Lead Generation with Backend API

echo ""
echo "================================================================================================="
echo "🧪 TESTING REAL LEAD GENERATION"
echo "================================================================================================="
echo ""

# Configuration
API_URL="http://localhost:8000"
EMAIL="asiphe.pamana@sics.co.za"
PASSWORD="your_password_here"  # Replace with actual password

echo "📝 Step 1: Login to get access token..."
echo ""

# Login and get token
LOGIN_RESPONSE=$(curl -s -X POST "${API_URL}/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=${EMAIL}&password=${PASSWORD}")

TOKEN=$(echo $LOGIN_RESPONSE | grep -o '"access_token":"[^"]*' | cut -d'"' -f4)

if [ -z "$TOKEN" ]; then
    echo "❌ Login failed!"
    echo "Response: $LOGIN_RESPONSE"
    echo ""
    echo "💡 Please update the PASSWORD in this script and try again."
    exit 1
fi

echo "✅ Login successful! Token obtained."
echo ""

echo "================================================================================================="
echo "📝 Step 2: Create Lead Generation Job"
echo "================================================================================================="
echo ""

# Create scraping job
SCRAPING_REQUEST='{
  "query": "digital marketing agencies",
  "location": "East London, South Africa",
  "max_results": 5,
  "use_apify": true
}'

echo "Request:"
echo "$SCRAPING_REQUEST"
echo ""

JOB_RESPONSE=$(curl -s -X POST "${API_URL}/api/v1/leads/scrape" \
  -H "Authorization: Bearer ${TOKEN}" \
  -H "Content-Type: application/json" \
  -d "${SCRAPING_REQUEST}")

echo "Response:"
echo "$JOB_RESPONSE" | python3 -m json.tool 2>/dev/null || echo "$JOB_RESPONSE"
echo ""

JOB_ID=$(echo $JOB_RESPONSE | grep -o '"job_id":[0-9]*' | cut -d':' -f2)

if [ -z "$JOB_ID" ]; then
    echo "❌ Failed to create scraping job!"
    exit 1
fi

echo "✅ Scraping job created! Job ID: $JOB_ID"
echo ""

echo "================================================================================================="
echo "📝 Step 3: Monitor Job Status"
echo "================================================================================================="
echo ""

echo "Monitoring job progress..."
echo ""

# Monitor job for up to 2 minutes
for i in {1..24}; do
    sleep 5
    
    STATUS_RESPONSE=$(curl -s -X GET "${API_URL}/api/v1/scraping-jobs/${JOB_ID}/status" \
      -H "Authorization: Bearer ${TOKEN}")
    
    STATUS=$(echo $STATUS_RESPONSE | grep -o '"status":"[^"]*' | cut -d'"' -f4)
    MESSAGE=$(echo $STATUS_RESPONSE | grep -o '"message":"[^"]*' | cut -d'"' -f4)
    
    echo "[$(date +%H:%M:%S)] Status: $STATUS - $MESSAGE"
    
    if [ "$STATUS" = "completed" ] || [ "$STATUS" = "failed" ]; then
        break
    fi
done

echo ""
echo "================================================================================================="
echo "📊 Final Results"
echo "================================================================================================="
echo ""

# Get final results
curl -s -X GET "${API_URL}/api/v1/scraping-jobs/${JOB_ID}" \
  -H "Authorization: Bearer ${TOKEN}" | python3 -m json.tool

echo ""
echo "================================================================================================="
echo "✅ TEST COMPLETE!"
echo "================================================================================================="
echo ""
echo "📝 Check the logs above for:"
echo "   ✅ Layer 1 (Apify): Emails from Google Maps"
echo "   ✅ Layer 2 (Website): Emails from website scraping"
echo "   ✅ Layer 3 (Hunter.io): Email verification"
echo "   ✅ Leads saved with BOTH email + phone"
echo ""

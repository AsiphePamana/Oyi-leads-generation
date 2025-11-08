#!/bin/bash
# Test the scraping status API endpoint

# Get the token from the user (you'll need to replace this)
TOKEN=$(cd "/home/asiphepamana/Documents/Development/Oyi Lead Generation/Oyi-backend/Oyi-leads-generation" && source venv/bin/activate && python -c "
from app.core.database import engine
from sqlalchemy import text

with engine.connect() as conn:
    result = conn.execute(text('SELECT access_token FROM users LIMIT 1'))
    row = result.fetchone()
    if row:
        print(row.access_token)
" 2>/dev/null)

echo "Testing API endpoint..."
echo "======================"

# Test if task status endpoint works
curl -s -H "Authorization: Bearer $TOKEN" "http://localhost:8000/api/v1/scraping/status/test-123" | python3 -m json.tool 2>/dev/null || echo "API call failed"

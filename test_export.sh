#!/bin/bash

# Test export functionality

echo "Testing export endpoints..."

# Get token from browser localStorage (you'll need to paste it)
echo "Please get your token from browser console:"
echo "localStorage.getItem('access_token') or localStorage.getItem('token')"
echo ""
read -p "Paste token here: " TOKEN

if [ -z "$TOKEN" ]; then
    echo "No token provided, exiting"
    exit 1
fi

echo ""
echo "Testing CSV export..."
curl -v -H "Authorization: Bearer $TOKEN" \
    "http://localhost:8000/api/v1/leads/export/csv?organization_id=5" \
    -o test_export.csv 2>&1 | grep -E "HTTP|< "

echo ""
echo "Testing Excel export..."
curl -v -H "Authorization: Bearer $TOKEN" \
    "http://localhost:8000/api/v1/leads/export/excel?organization_id=5" \
    -o test_export.xlsx 2>&1 | grep -E "HTTP|< "

echo ""
echo "Files created:"
ls -lh test_export.* 2>/dev/null || echo "No files created"

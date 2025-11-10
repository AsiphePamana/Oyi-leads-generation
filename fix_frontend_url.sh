#!/bin/bash
# Fix FRONTEND_URL in .env file to use correct port (3001 instead of 3000)

ENV_FILE="/home/asiphepamana/Documents/Development/Oyi Lead Generation/Oyi-backend/Oyi-leads-generation/.env"

echo "=================================================="
echo "  Fixing FRONTEND_URL Configuration"
echo "=================================================="
echo ""
echo "Current setting:"
grep "FRONTEND_URL" "$ENV_FILE"
echo ""

# Create backup
cp "$ENV_FILE" "$ENV_FILE.backup.$(date +%Y%m%d_%H%M%S)"
echo "✅ Backup created"

# Update FRONTEND_URL from port 3000 to 3001
sed -i 's|FRONTEND_URL=http://192.168.0.137:3000|FRONTEND_URL=http://192.168.0.137:3001|g' "$ENV_FILE"

echo ""
echo "New setting:"
grep "FRONTEND_URL" "$ENV_FILE"
echo ""
echo "=================================================="
echo "  ✅ FRONTEND_URL Updated to Port 3001"
echo "=================================================="
echo ""
echo "⚠️  IMPORTANT: You must restart the backend for changes to take effect!"
echo ""
echo "To restart backend:"
echo "  1. Press Ctrl+C in the backend terminal"
echo "  2. Run: uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"
echo ""

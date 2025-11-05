#!/bin/bash

echo "================================================================================"
echo "  CORS BLOCKING ROOT CAUSE INVESTIGATION"
echo "================================================================================"

echo ""
echo "[STEP 1] CHECK ALEMBIC MIGRATIONS"
echo "--------------------------------------------------------------------------------"

if [ -d "alembic/versions" ]; then
    echo "✅ Alembic directory exists"
    migration_count=$(ls -1 alembic/versions/*.py 2>/dev/null | grep -v __pycache__ | wc -l)
    echo "   Total migration files: $migration_count"
    
    echo ""
    echo "Migration files:"
    ls -lh alembic/versions/*.py 2>/dev/null | grep -v __pycache__ | awk '{print "   ", $9, "(" $5 ")"}'
    
    echo ""
    echo "Latest migration:"
    latest=$(ls -t alembic/versions/*.py 2>/dev/null | grep -v __pycache__ | head -1)
    if [ -n "$latest" ]; then
        echo "   File: $(basename $latest)"
        echo "   Date: $(stat -c %y "$latest" | cut -d' ' -f1)"
    fi
else
    echo "❌ No alembic/versions directory found!"
fi

echo ""
echo "[STEP 2] CHECK ALEMBIC.INI CONFIGURATION"
echo "--------------------------------------------------------------------------------"

if [ -f "alembic.ini" ]; then
    echo "✅ alembic.ini exists"
    echo ""
    echo "Database URL configuration:"
    grep "sqlalchemy.url" alembic.ini | head -1
else
    echo "❌ alembic.ini not found!"
fi

echo ""
echo "[STEP 3] CHECK MODEL FILES"
echo "--------------------------------------------------------------------------------"

echo "Campaign model:"
if [ -f "app/models/campaign.py" ]; then
    echo "✅ app/models/campaign.py exists"
    echo ""
    echo "Checking for 'status' column definition:"
    grep -n "status" app/models/campaign.py | head -5
else
    echo "❌ Campaign model not found!"
fi

echo ""
echo "Lead model:"
if [ -f "app/models/lead.py" ]; then
    echo "✅ app/models/lead.py exists"
else
    echo "❌ Lead model not found!"
fi

echo ""
echo "[STEP 4] CHECK CORS CONFIGURATION IN MAIN.PY"
echo "--------------------------------------------------------------------------------"

if [ -f "app/main.py" ]; then
    echo "✅ app/main.py exists"
    echo ""
    echo "CORS Middleware configuration:"
    grep -A 10 "CORSMiddleware" app/main.py | head -15
    
    echo ""
    echo "Exception handlers:"
    grep -n "@app.exception_handler" app/main.py
else
    echo "❌ app/main.py not found!"
fi

echo ""
echo "[STEP 5] CHECK ENVIRONMENT CONFIGURATION"
echo "--------------------------------------------------------------------------------"

if [ -f ".env.example" ]; then
    echo "✅ .env.example exists"
    echo ""
    echo "ALLOWED_ORIGINS configuration:"
    grep "ALLOWED_ORIGINS" .env.example
else
    echo "⚠️  .env.example not found"
fi

echo ""
echo "[STEP 6] CHECK API ENDPOINT FILES"
echo "--------------------------------------------------------------------------------"

echo "Checking critical endpoint files:"
for file in app/api/v1/campaigns.py app/api/v1/leads.py app/api/v1/organizations.py app/api/v1/super_admin.py; do
    if [ -f "$file" ]; then
        lines=$(wc -l < "$file")
        echo "✅ $file ($lines lines)"
    else
        echo "❌ $file - MISSING"
    fi
done

echo ""
echo "[STEP 7] CHECK FOR COMMON ERROR PATTERNS"
echo "--------------------------------------------------------------------------------"

echo "Searching for database queries without error handling:"
echo ""

# Check campaigns.py for unhandled queries
if [ -f "app/api/v1/campaigns.py" ]; then
    echo "In campaigns.py:"
    grep -n "db.query(Campaign)" app/api/v1/campaigns.py | head -3
    echo ""
    echo "Error handling (try/except blocks):"
    grep -n "try:" app/api/v1/campaigns.py | wc -l | awk '{print "   Found " $1 " try blocks"}'
fi

echo ""
echo "================================================================================"
echo "  SUMMARY"
echo "================================================================================"

echo ""
echo "🔍 CORS BLOCKING HAPPENS WHEN:"
echo "1. Frontend makes API request"
echo "2. Backend endpoint tries to query database"
echo "3. ❌ Query fails (missing column, wrong syntax, etc.)"
echo "4. ❌ Backend throws 500 error"
echo "5. ❌ Error response doesn't have CORS headers"
echo "6. ❌ Browser blocks the response"
echo "7. ❌ Frontend shows 'CORS blocked' instead of real error"
echo ""
echo "✅ FIXES APPLIED:"
echo "1. Added exception handlers with CORS headers in main.py"
echo "2. Added error handling for campaigns.status in super_admin.py"
echo "3. Created missing database tables"
echo ""
echo "📋 NEXT STEPS:"
echo "1. Run with venv: source venv/bin/activate && python investigate_cors.py"
echo "2. Check production logs on Render"
echo "3. Deploy the CORS header fixes"
echo ""
echo "================================================================================"

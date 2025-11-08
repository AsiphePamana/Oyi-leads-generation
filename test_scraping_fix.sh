#!/bin/bash
# Comprehensive test script for scraping fixes

PROJECT_DIR="/home/asiphepamana/Documents/Development/Oyi Lead Generation/Oyi-backend/Oyi-leads-generation"
cd "$PROJECT_DIR"

echo "=========================================="
echo "  SCRAPING FIX VERIFICATION TEST"
echo "=========================================="
echo ""

# 1. Check services are running
echo "1️⃣  CHECKING SERVICES..."
echo "   Backend:"
BACKEND_STATUS=$(curl -s http://localhost:8000/health 2>/dev/null)
if [ $? -eq 0 ]; then
    echo "   ✅ Backend is running"
else
    echo "   ❌ Backend is NOT running"
    exit 1
fi

echo "   Frontend:"
FRONTEND_PORT=$(netstat -tlnp 2>/dev/null | grep 3001 | wc -l)
if [ $FRONTEND_PORT -gt 0 ]; then
    echo "   ✅ Frontend is running on port 3001"
else
    echo "   ❌ Frontend is NOT running"
    exit 1
fi

echo "   Celery:"
CELERY_COUNT=$(ps aux | grep "celery.*worker" | grep -v grep | wc -l)
if [ $CELERY_COUNT -gt 0 ]; then
    echo "   ✅ Celery is running ($CELERY_COUNT processes)"
else
    echo "   ❌ Celery is NOT running"
    exit 1
fi

echo ""

# 2. Clear old test data
echo "2️⃣  CLEARING OLD TEST DATA..."
source venv/bin/activate
python -c "
from app.core.database import engine
from sqlalchemy import text

with engine.connect() as conn:
    # Count existing
    result = conn.execute(text('SELECT COUNT(*) as count FROM leads WHERE job_title = \\'hotels\\' OR company LIKE \\'%hotel%\\''))
    existing = result.fetchone().count
    print(f'   Found {existing} existing hotel leads')
    
    # Delete old ones
    result = conn.execute(text('DELETE FROM leads WHERE job_title = \\'hotels\\' OR company LIKE \\'%hotel%\\''))
    conn.commit()
    print(f'   ✅ Cleared old hotel leads')
" 2>/dev/null

echo ""

# 3. Verify code has the fixes
echo "3️⃣  VERIFYING CODE FIXES..."
if grep -q "target_reached = False" app/workers/scraping_tasks.py; then
    echo "   ✅ target_reached flag found"
else
    echo "   ❌ target_reached flag NOT found"
fi

if grep -q "target_reached = True  # Signal outer loop to stop" app/workers/scraping_tasks.py; then
    echo "   ✅ target_reached flag set on target reached"
else
    echo "   ❌ target_reached flag NOT set properly"
fi

if grep -q "# Don't send batch progress updates to frontend" app/workers/scraping_tasks.py; then
    echo "   ✅ Batch progress update removed"
else
    echo "   ❌ Batch progress update still present"
fi

echo ""

# 4. Monitor log file
echo "4️⃣  MONITORING CELERY LOGS..."
echo "   Celery log file: /tmp/celery.log"
echo "   Last 5 lines:"
tail -5 /tmp/celery.log 2>/dev/null | sed 's/^/   /'

echo ""

# 5. Instructions
echo "=========================================="
echo "  TEST READY!"
echo "=========================================="
echo ""
echo "📝 NEXT STEPS:"
echo ""
echo "1. Open browser: http://192.168.0.240:3001/leads/generate"
echo ""
echo "2. Fill in the form:"
echo "   • Business Type: hotels"
echo "   • Location: Cape Town"
echo "   • Number of Leads: 5"
echo "   • Click 'Generate Leads'"
echo ""
echo "3. Watch the progress bar update:"
echo "   0%   → Starting... (0/5 complete leads)"
echo "   20%  → Found 1/5 complete leads (ETA: ~3m)"
echo "   40%  → Found 2/5 complete leads (ETA: ~2m)"
echo "   60%  → Found 3/5 complete leads (ETA: ~1.5m)"
echo "   80%  → Found 4/5 complete leads (ETA: ~45s)"
echo "   100% → Complete! Found 5/5 complete leads"
echo ""
echo "4. Monitor Celery logs in another terminal:"
echo "   tail -f /tmp/celery.log | grep -E '✅ Created COMPLETE|🎯 Target reached|Starting'"
echo ""
echo "5. After completion, run this to verify:"
echo "   ./verify_results.sh"
echo ""
echo "=========================================="

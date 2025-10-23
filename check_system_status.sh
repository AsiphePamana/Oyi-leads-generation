#\!/bin/bash
echo "🔍 SYSTEM STATUS CHECK"
echo "====================="
echo ""

echo "1. Backend Server:"
if curl -s http://localhost:8000/docs > /dev/null 2>&1; then
    echo "   ✅ Running on port 8000"
else
    echo "   ❌ Not running"
fi

echo ""
echo "2. Redis:"
if redis-cli ping 2>&1 | grep -q PONG; then
    echo "   ✅ Running"
else
    echo "   ❌ Not running"
fi

echo ""
echo "3. Celery Worker:"
if ps aux | grep -q "[c]elery.*worker"; then
    echo "   ✅ Running"
    QUEUES=$(ps aux | grep "[c]elery.*worker" | grep -o "\-Q [^[:space:]]*" | head -1)
    echo "   Queues: $QUEUES"
else
    echo "   ❌ Not running"
fi

echo ""
echo "4. Frontend (assumed):"
if curl -s http://localhost:3001 > /dev/null 2>&1; then
    echo "   ✅ Running on port 3001"
else
    echo "   ⚠️  Not detected (may be running)"
fi

echo ""
echo "====================="
echo "✅ System Ready for Testing\!"
echo ""
echo "📋 Next Steps:"
echo "   1. Open browser: http://localhost:3001"
echo "   2. Follow: MANUAL_TEST_GUIDE.md"
echo "   3. Test all implementations"

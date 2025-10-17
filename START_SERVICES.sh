#!/bin/bash

# Start All Services for Oyi Lead Generation
# This script starts Redis, Celery, FastAPI, and React frontend

echo "🚀 Starting Oyi Lead Generation Services..."
echo ""

# Check if Redis is running
echo "1️⃣ Checking Redis..."
if pgrep -x "redis-server" > /dev/null
then
    echo "✅ Redis is already running"
else
    echo "⚡ Starting Redis..."
    redis-server &
    sleep 2
    echo "✅ Redis started"
fi
echo ""

# Start Celery Worker
echo "2️⃣ Starting Celery Worker..."
cd "$(dirname "$0")"
celery -A app.core.celery_app worker --loglevel=info --concurrency=4 &
CELERY_PID=$!
echo "✅ Celery Worker started (PID: $CELERY_PID)"
echo ""

# Start Celery Beat (for scheduled tasks)
echo "3️⃣ Starting Celery Beat..."
celery -A app.core.celery_app beat --loglevel=info &
BEAT_PID=$!
echo "✅ Celery Beat started (PID: $BEAT_PID)"
echo ""

# Start FastAPI
echo "4️⃣ Starting FastAPI..."
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 &
FASTAPI_PID=$!
echo "✅ FastAPI started (PID: $FASTAPI_PID)"
echo "   URL: http://localhost:8000"
echo "   Docs: http://localhost:8000/docs"
echo ""

# Start React Frontend
echo "5️⃣ Starting React Frontend..."
cd frontend
npm run dev &
FRONTEND_PID=$!
echo "✅ Frontend started (PID: $FRONTEND_PID)"
echo "   URL: http://localhost:5173"
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🎉 ALL SERVICES STARTED!"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "📊 Service Status:"
echo "   Redis:    ✅ Running"
echo "   Celery:   ✅ Running (PID: $CELERY_PID)"
echo "   Beat:     ✅ Running (PID: $BEAT_PID)"
echo "   FastAPI:  ✅ Running (PID: $FASTAPI_PID)"
echo "   Frontend: ✅ Running (PID: $FRONTEND_PID)"
echo ""
echo "🌐 URLs:"
echo "   Frontend:  http://localhost:5173"
echo "   Backend:   http://localhost:8000"
echo "   API Docs:  http://localhost:8000/docs"
echo ""
echo "⚠️  Press Ctrl+C to stop all services"
echo ""

# Wait for Ctrl+C
trap "echo ''; echo '🛑 Stopping all services...'; kill $CELERY_PID $BEAT_PID $FASTAPI_PID $FRONTEND_PID 2>/dev/null; exit" INT

# Keep script running
wait

#!/bin/bash

# Oyi Lead Generator - Start All Servers
# This script starts all required services

PROJECT_DIR="/home/asiphepamana/Documents/Development/Oyi Lead Generation/Oyi-backend/Oyi-leads-generation"
cd "$PROJECT_DIR"

echo "=========================================="
echo "🚀 Starting Oyi Lead Generator Services"
echo "=========================================="
echo ""

# Activate virtual environment
source venv/bin/activate

# Kill existing processes
echo "🛑 Stopping existing services..."
pkill -f "uvicorn|vite|celery" 2>/dev/null
sleep 2

# Start Backend
echo "🔧 Starting Backend (Port 8000)..."
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload > logs/backend.log 2>&1 &
sleep 3

# Start Frontend
echo "⚛️  Starting Frontend (Port 3000)..."
cd frontend
npm run dev > ../logs/frontend.log 2>&1 &
cd ..
sleep 3

# Start Celery Worker with ALL queues
echo "📦 Starting Celery Worker (with all queues)..."
celery -A app.core.celery_app worker \
  --loglevel=info \
  --queues=email,campaigns,scraping,celery \
  --logfile="logs/Celery Worker.log" > /dev/null 2>&1 &
sleep 3

# Start Celery Beat
echo "⏰ Starting Celery Beat..."
celery -A app.core.celery_app beat \
  --loglevel=info \
  --logfile="logs/Celery Beat.log" > /dev/null 2>&1 &
sleep 2

echo ""
echo "=========================================="
echo "✅ All Services Started!"
echo "=========================================="
echo ""
echo "📊 Service URLs:"
echo "  - Frontend:  http://localhost:3000"
echo "  - Backend:   http://localhost:8000"
echo "  - API Docs:  http://localhost:8000/docs"
echo ""
echo "🔑 Login Credentials:"
echo "  - Email:    admin@sics.co.za"
echo "  - Password: Admin@123"
echo ""
echo "📝 Logs:"
echo "  - Backend:       logs/backend.log"
echo "  - Frontend:      logs/frontend.log"
echo "  - Celery Worker: logs/Celery Worker.log"
echo "  - Celery Beat:   logs/Celery Beat.log"
echo ""
echo "To check status, run: ./check_servers.sh"
echo "=========================================="

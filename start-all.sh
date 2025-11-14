#!/bin/bash

# Start All Services Script
# This script starts Backend, Celery Worker, and Frontend simultaneously

echo " Starting All Services..."
echo "================================"

# Get the script directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Activate virtual environment
source venv/bin/activate

# Start Backend (with virtual environment)
echo " Starting Backend on http://localhost:8000..."
source venv/bin/activate && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 --workers 4 --timeout-keep-alive 75 &
BACKEND_PID=$!

# Wait a bit for backend to start
sleep 3

# Start Celery Worker - Production config for 20+ concurrent users
echo "  Starting Celery Worker..."
source venv/bin/activate && celery -A app.core.celery_app worker --loglevel=info --concurrency=20 --max-tasks-per-child=1000 -Q campaigns,email,scraping,celery &
CELERY_PID=$!

# Wait a bit for celery to start
sleep 2

# Start Frontend (in frontend directory)
echo " Starting Frontend on http://localhost:3001..."
cd frontend
VITE_API_URL=http://192.168.0.185:8000 npm run dev &
FRONTEND_PID=$!

# Return to root directory
cd ..

echo ""
echo " All Services Started!"
echo "================================"
echo " Backend:  http://localhost:8000"
echo " API Docs: http://localhost:8000/docs"
echo " Frontend: http://localhost:3001"
echo "  Celery:  Running in background"
echo ""
echo "Process IDs:"
echo "  Backend PID:  $BACKEND_PID"
echo "  Celery PID:   $CELERY_PID"
echo "  Frontend PID: $FRONTEND_PID"
echo ""
echo "Press Ctrl+C to stop all services..."
echo "================================"

# Function to cleanup on exit
cleanup() {
    echo ""
    echo " Stopping all services..."
    kill $BACKEND_PID 2>/dev/null
    kill $CELERY_PID 2>/dev/null
    kill $FRONTEND_PID 2>/dev/null
    echo " All services stopped"
    exit 0
}

# Trap Ctrl+C and call cleanup
trap cleanup INT TERM

# Wait for all background processes
wait

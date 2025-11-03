#!/bin/bash
echo "🔄 Restarting All Services..."
echo "================================"

# Stop all running services
echo "⏹️  Stopping old processes..."
pkill -f "uvicorn.*8000" 2>/dev/null
pkill -f "celery.*worker" 2>/dev/null  
pkill -f "vite.*3000" 2>/dev/null
sleep 2

# Start everything again
echo ""
echo "🚀 Starting services with updated CORS configuration..."
./start-all.sh

#!/bin/bash

# Start Backend with Virtual Environment
# This ensures all dependencies are available

echo "🚀 Starting Backend with Virtual Environment..."
echo ""

# Navigate to project directory
cd "$(dirname "$0")" || exit 1

# Activate virtual environment
echo "1️⃣ Activating virtual environment..."
source venv/bin/activate
echo "✅ Virtual environment activated"
echo ""

# Kill any existing uvicorn processes
echo "2️⃣ Stopping any existing backend..."
pkill -f uvicorn
sleep 2
echo "✅ Cleaned up"
echo ""

# Start FastAPI
echo "3️⃣ Starting FastAPI backend..."
echo "   URL: http://localhost:8000"
echo "   Docs: http://localhost:8000/docs"
echo ""
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

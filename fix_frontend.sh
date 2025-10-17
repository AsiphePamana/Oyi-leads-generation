#!/bin/bash

# Fix Frontend Script
# Kills stale processes and starts frontend fresh

echo "🔧 Fixing Frontend..."
echo ""

# Kill all vite and npm dev processes
echo "1️⃣ Killing stale processes..."
pkill -f vite
pkill -f "npm.*dev"
sleep 2
echo "✅ Processes killed"
echo ""

# Check if port 5173 is free
echo "2️⃣ Checking port 5173..."
if lsof -i :5173 > /dev/null 2>&1; then
    echo "⚠️  Port 5173 still in use, forcing kill..."
    lsof -ti :5173 | xargs kill -9 2>/dev/null
    sleep 1
fi
echo "✅ Port 5173 is free"
echo ""

# Navigate to frontend directory
cd "$(dirname "$0")/frontend" || exit 1

# Start frontend
echo "3️⃣ Starting frontend..."
echo ""
npm run dev

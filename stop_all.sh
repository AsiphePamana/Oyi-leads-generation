#!/bin/bash

# Oyi Lead Generation - Stop All Services
# This script stops all running services

echo "🛑 Stopping Oyi Lead Generation Platform..."
echo "=========================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to stop processes by name
stop_process() {
    local process_name=$1
    local pids=$(pgrep -f "$process_name")
    
    if [ -z "$pids" ]; then
        echo -e "${BLUE}ℹ️  No ${process_name} processes found${NC}"
    else
        echo -e "${BLUE}🛑 Stopping ${process_name}...${NC}"
        kill $pids 2>/dev/null
        sleep 1
        
        # Force kill if still running
        pids=$(pgrep -f "$process_name")
        if [ ! -z "$pids" ]; then
            echo -e "${RED}   ⚠️  Force killing ${process_name}...${NC}"
            kill -9 $pids 2>/dev/null
        fi
        
        echo -e "${GREEN}   ✅ ${process_name} stopped${NC}"
    fi
}

# Stop all services
stop_process "uvicorn app.main:app"
stop_process "celery.*worker"
stop_process "celery.*beat"
stop_process "celery.*flower"
stop_process "npm run dev"

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}✅ All Services Stopped!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# Optional: Stop Redis if it was started by the script
read -p "Do you want to stop Redis Docker container? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    docker stop oyi-redis 2>/dev/null
    docker rm oyi-redis 2>/dev/null
    echo -e "${GREEN}✅ Redis stopped${NC}"
fi

echo ""
echo -e "${BLUE}💡 To start again, run: ./start_all.sh${NC}"

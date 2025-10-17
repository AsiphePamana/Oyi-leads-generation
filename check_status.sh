#!/bin/bash

# Check status of all services

echo "📊 Oyi Platform Status Check"
echo "=========================================="

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m'

check_service() {
    local name=$1
    local process=$2
    local port=$3
    
    echo -e "${BLUE}${name}:${NC}"
    
    # Check process
    if pgrep -f "$process" > /dev/null; then
        echo -e "  Process: ${GREEN}✅ Running${NC}"
        
        # Check port if provided
        if [ ! -z "$port" ]; then
            if lsof -i:$port > /dev/null 2>&1; then
                echo -e "  Port $port: ${GREEN}✅ Listening${NC}"
            else
                echo -e "  Port $port: ${RED}❌ Not listening${NC}"
            fi
        fi
    else
        echo -e "  Process: ${RED}❌ Not running${NC}"
    fi
    echo ""
}

# Check services
check_service "FastAPI Backend" "uvicorn app.main:app" "8000"
check_service "Celery Worker" "celery.*worker"
check_service "Celery Beat" "celery.*beat"
check_service "Flower Monitor" "celery.*flower" "5555"
check_service "Frontend" "npm run dev" "3000"

# Check Redis
echo -e "${BLUE}Redis:${NC}"
if redis-cli ping > /dev/null 2>&1; then
    echo -e "  Status: ${GREEN}✅ Running${NC}"
else
    echo -e "  Status: ${RED}❌ Not running${NC}"
fi
echo ""

# Check PostgreSQL
echo -e "${BLUE}PostgreSQL:${NC}"
if pg_isready -h localhost -p 5432 > /dev/null 2>&1; then
    echo -e "  Status: ${GREEN}✅ Running${NC}"
else
    echo -e "  Status: ${RED}❌ Not running${NC}"
fi
echo ""

echo "=========================================="
echo -e "${BLUE}📝 Quick Links:${NC}"
echo "  Backend API:    http://localhost:8000"
echo "  API Docs:       http://localhost:8000/docs"
echo "  Flower:         http://localhost:5555"
echo "  Frontend:       http://localhost:3000"
echo ""
echo -e "${BLUE}📊 View Logs:${NC}"
echo "  Backend:  tail -f logs/FastAPI_Backend.log"
echo "  Worker:   tail -f logs/Celery_Worker.log"
echo "  Beat:     tail -f logs/Celery_Beat.log"

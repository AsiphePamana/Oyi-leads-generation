#!/bin/bash

# Simple Service Checker
# Shows which services are running and which need to be started

echo "🔍 Checking Oyi Lead Generation Services..."
echo ""

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check Redis
echo -n "Redis (port 6379): "
if redis-cli ping > /dev/null 2>&1; then
    echo -e "${GREEN}✅ Running${NC}"
else
    echo -e "${RED}❌ Not running${NC}"
    echo -e "${YELLOW}   Start with: redis-server${NC}"
fi

# Check PostgreSQL
echo -n "PostgreSQL: "
if systemctl is-active --quiet postgresql 2>/dev/null || pg_isready > /dev/null 2>&1; then
    echo -e "${GREEN}✅ Running${NC}"
else
    echo -e "${RED}❌ Not running${NC}"
    echo -e "${YELLOW}   Start with: sudo systemctl start postgresql${NC}"
fi

# Check FastAPI (port 8000)
echo -n "FastAPI (port 8000): "
if lsof -Pi :8000 -sTCP:LISTEN -t >/dev/null 2>&1; then
    echo -e "${GREEN}✅ Running${NC}"
else
    echo -e "${RED}❌ Not running${NC}"
    echo -e "${YELLOW}   Start with: uvicorn app.main:app --reload${NC}"
fi

# Check Celery
echo -n "Celery Worker: "
if pgrep -f "celery.*worker" > /dev/null 2>&1; then
    echo -e "${GREEN}✅ Running${NC}"
else
    echo -e "${RED}❌ Not running${NC}"
    echo -e "${YELLOW}   Start with: celery -A app.core.celery_app worker --loglevel=info${NC}"
fi

# Check Frontend (port 5173)
echo -n "Frontend (port 5173): "
if lsof -Pi :5173 -sTCP:LISTEN -t >/dev/null 2>&1; then
    echo -e "${GREEN}✅ Running${NC}"
else
    echo -e "${RED}❌ Not running${NC}"
    echo -e "${YELLOW}   Start with: cd frontend && npm run dev${NC}"
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "📝 Quick Start Commands:"
echo ""
echo "Terminal 1: redis-server"
echo "Terminal 2: celery -A app.core.celery_app worker --loglevel=info"
echo "Terminal 3: uvicorn app.main:app --reload"
echo "Terminal 4: cd frontend && npm run dev"
echo ""
echo "Then run: python health_check.py"
echo ""

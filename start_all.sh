#!/bin/bash

# Oyi Lead Generation - Start All Services
# This script starts all backend services and the frontend

echo "🚀 Starting Oyi Lead Generation Platform..."
echo "=========================================="

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}⚠️  Virtual environment not found. Creating...${NC}"
    python3 -m venv venv
    echo -e "${GREEN}✅ Virtual environment created${NC}"
fi

# Activate virtual environment
echo -e "${BLUE}📦 Activating virtual environment...${NC}"
source venv/bin/activate

# Install/update dependencies
echo -e "${BLUE}📦 Installing dependencies...${NC}"
pip install -r requirements.txt --quiet

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}⚠️  .env file not found. Creating from .env.example...${NC}"
    if [ -f ".env.example" ]; then
        cp .env.example .env
        echo -e "${GREEN}✅ .env file created. Please configure it with your API keys.${NC}"
    else
        echo -e "${YELLOW}⚠️  .env.example not found. Please create .env manually.${NC}"
    fi
fi

# Check if Redis is running
echo -e "${BLUE}🔍 Checking Redis...${NC}"
if ! redis-cli ping > /dev/null 2>&1; then
    echo -e "${YELLOW}⚠️  Redis not running. Starting Redis with Docker...${NC}"
    docker run -d --name oyi-redis -p 6379:6379 redis:7-alpine
    sleep 2
    echo -e "${GREEN}✅ Redis started${NC}"
else
    echo -e "${GREEN}✅ Redis is running${NC}"
fi

# Check if PostgreSQL is running
echo -e "${BLUE}🔍 Checking PostgreSQL...${NC}"
if ! pg_isready -h localhost -p 5432 > /dev/null 2>&1; then
    echo -e "${YELLOW}⚠️  PostgreSQL not running. Please start PostgreSQL or use Docker Compose.${NC}"
else
    echo -e "${GREEN}✅ PostgreSQL is running${NC}"
fi

# Create logs directory
mkdir -p logs

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}🎉 Starting All Services...${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# Function to start a service in a new terminal
start_service() {
    local name=$1
    local command=$2
    local log_file="logs/${name}.log"
    
    echo -e "${BLUE}▶️  Starting ${name}...${NC}"
    
    # Start in background and redirect output to log file
    nohup bash -c "source venv/bin/activate && $command" > "$log_file" 2>&1 &
    local pid=$!
    
    echo -e "${GREEN}   ✅ ${name} started (PID: ${pid})${NC}"
    echo -e "${BLUE}   📝 Logs: ${log_file}${NC}"
    echo ""
    
    sleep 1
}

# Start FastAPI Backend
start_service "FastAPI Backend" "uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"

# Start Celery Worker
start_service "Celery Worker" "celery -A app.workers.celery_app worker --loglevel=info --queues=emails,campaigns,followups,scraping"

# Start Celery Beat (Scheduler)
start_service "Celery Beat" "celery -A app.workers.celery_app beat --loglevel=info"

# Start Flower (Celery Monitoring)
start_service "Flower" "celery -A app.workers.celery_app flower --port=5555"

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}✅ All Backend Services Started!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo -e "${BLUE}📊 Service URLs:${NC}"
echo -e "   🌐 Backend API:      http://localhost:8000"
echo -e "   📚 API Docs:         http://localhost:8000/docs"
echo -e "   🌸 Flower Monitor:   http://localhost:5555"
echo ""
echo -e "${BLUE}📝 Log Files:${NC}"
echo -e "   Backend:    logs/FastAPI_Backend.log"
echo -e "   Worker:     logs/Celery_Worker.log"
echo -e "   Beat:       logs/Celery_Beat.log"
echo -e "   Flower:     logs/Flower.log"
echo ""
echo -e "${YELLOW}💡 Tips:${NC}"
echo -e "   • View logs: tail -f logs/FastAPI_Backend.log"
echo -e "   • Stop all: ./stop_all.sh"
echo -e "   • Check status: ps aux | grep -E 'uvicorn|celery|flower'"
echo ""

# Check if frontend directory exists
FRONTEND_DIR="frontend"
if [ -d "$FRONTEND_DIR" ]; then
    echo -e "${BLUE}🎨 Starting Frontend...${NC}"
    cd "$FRONTEND_DIR"
    
    # Check if node_modules exists
    if [ ! -d "node_modules" ]; then
        echo -e "${YELLOW}⚠️  Installing frontend dependencies...${NC}"
        npm install
    fi
    
    # Start frontend in background
    nohup npm run dev > ../Oyi-backend/Oyi-leads-generation/logs/Frontend.log 2>&1 &
    echo -e "${GREEN}   ✅ Frontend started${NC}"
    echo -e "${BLUE}   🌐 Frontend URL: http://localhost:3000${NC}"
    echo -e "${BLUE}   📝 Logs: logs/Frontend.log${NC}"
    echo ""
    
    cd - > /dev/null
else
    echo -e "${YELLOW}⚠️  Frontend directory not found at: $FRONTEND_DIR${NC}"
    echo -e "${YELLOW}   Skipping frontend startup.${NC}"
    echo ""
fi

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}🎉 Oyi Platform is Ready!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo -e "${BLUE}🚀 Next Steps:${NC}"
echo -e "   1. Configure .env file with your API keys"
echo -e "   2. Run database migrations: alembic upgrade head"
echo -e "   3. Open http://localhost:8000/docs to test the API"
echo -e "   4. Open http://localhost:3000 to use the platform"
echo ""
echo -e "${YELLOW}⚠️  Press Ctrl+C to stop monitoring (services will continue running)${NC}"
echo ""

# Keep script running to show logs
tail -f logs/FastAPI_Backend.log

# 🚀 Running the Oyi Lead Generation Platform

Complete guide to starting and managing all services.

---

## 📋 Prerequisites

Before starting, ensure you have:

- ✅ Python 3.9+
- ✅ Node.js 16+
- ✅ PostgreSQL 13+
- ✅ Redis 6+
- ✅ Docker (optional, for Redis)

---

## 🎯 Quick Start (Automated)

### **Option 1: Start Everything**

```bash
# Make scripts executable (first time only)
chmod +x start_all.sh stop_all.sh check_status.sh

# Start all services
./start_all.sh
```

This will automatically:
1. ✅ Activate virtual environment
2. ✅ Install dependencies
3. ✅ Start Redis (if not running)
4. ✅ Start FastAPI backend
5. ✅ Start Celery worker
6. ✅ Start Celery beat scheduler
7. ✅ Start Flower monitoring
8. ✅ Start Frontend (if available)

### **Option 2: Check Status**

```bash
./check_status.sh
```

### **Option 3: Stop Everything**

```bash
./stop_all.sh
```

---

## 🔧 Manual Start (Step by Step)

If you prefer to start services manually:

### **1. Activate Virtual Environment**

```bash
# Create virtual environment (first time only)
python3 -m venv venv

# Activate
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### **2. Configure Environment**

```bash
# Copy example env file
cp .env.example .env

# Edit with your API keys
nano .env
```

**Required API Keys:**
```bash
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/oyi_leads

# Redis
REDIS_URL=redis://localhost:6379/0

# Google Places API
GOOGLE_PLACES_API_KEY=your_key_here
GOOGLE_PLACES_ENABLED=true

# OpenAI
OPENAI_API_KEY=sk-your_key_here
OPENAI_MODEL=gpt-4

# Hunter.io
HUNTER_IO_API_KEY=your_key_here

# Calendly
CALENDLY_API_KEY=your_key_here
CALENDLY_USER_URI=https://api.calendly.com/users/YOUR_ID
CALENDLY_EVENT_TYPE_URI=https://api.calendly.com/event_types/YOUR_TYPE

# Email (SMTP)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your_email@gmail.com
SMTP_PASSWORD=your_app_password
SMTP_USE_TLS=true

# Email (IMAP)
IMAP_HOST=imap.gmail.com
IMAP_PORT=993
IMAP_USERNAME=your_email@gmail.com
IMAP_PASSWORD=your_app_password
IMAP_USE_SSL=true
```

### **3. Start Redis**

```bash
# Option A: Docker
docker run -d --name oyi-redis -p 6379:6379 redis:7-alpine

# Option B: Local Redis
redis-server
```

### **4. Start PostgreSQL**

```bash
# Make sure PostgreSQL is running
pg_isready

# Run migrations
alembic upgrade head
```

### **5. Start Backend Services**

**Terminal 1 - FastAPI:**
```bash
source venv/bin/activate
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

**Terminal 2 - Celery Worker:**
```bash
source venv/bin/activate
celery -A app.workers.celery_app worker --loglevel=info --queues=emails,campaigns,followups,scraping
```

**Terminal 3 - Celery Beat:**
```bash
source venv/bin/activate
celery -A app.workers.celery_app beat --loglevel=info
```

**Terminal 4 - Flower (Optional):**
```bash
source venv/bin/activate
celery -A app.workers.celery_app flower --port=5555
```

### **6. Start Frontend**

```bash
cd ../Oyi-frontend
npm install  # First time only
npm run dev
```

---

## 🌐 Access URLs

Once all services are running:

| Service | URL | Description |
|---------|-----|-------------|
| **Backend API** | http://localhost:8000 | Main API |
| **API Documentation** | http://localhost:8000/docs | Swagger UI |
| **Flower Monitor** | http://localhost:5555 | Celery task monitoring |
| **Frontend** | http://localhost:3000 | Web interface |
| **WebSocket** | ws://localhost:8000/api/v1/ws/{user_id} | Real-time notifications |

---

## 📊 Monitoring

### **View Logs**

```bash
# Backend logs
tail -f logs/FastAPI_Backend.log

# Celery worker logs
tail -f logs/Celery_Worker.log

# Celery beat logs
tail -f logs/Celery_Beat.log

# Flower logs
tail -f logs/Flower.log

# Frontend logs
tail -f logs/Frontend.log
```

### **Check Service Status**

```bash
# Quick status check
./check_status.sh

# Or manually
ps aux | grep -E 'uvicorn|celery|flower|npm'
```

### **Monitor Celery Tasks**

1. Open Flower: http://localhost:5555
2. View:
   - Active tasks
   - Task history
   - Worker status
   - Task statistics

### **Monitor Redis**

```bash
# Connect to Redis CLI
redis-cli

# Check keys
KEYS *

# Monitor commands
MONITOR
```

---

## 🧪 Testing the Platform

### **1. Test Backend API**

```bash
# Health check
curl http://localhost:8000/health

# API docs
open http://localhost:8000/docs
```

### **2. Test Automation Features**

```bash
# Run tests
pytest tests/test_automation_services.py -v
pytest tests/test_automation_workflow.py -v

# Run all tests
pytest -v
```

### **3. Test WebSocket**

```javascript
// In browser console
const ws = new WebSocket('ws://localhost:8000/api/v1/ws/1?token=your_token');
ws.onmessage = (event) => console.log('Received:', JSON.parse(event.data));
```

### **4. Test Celery Tasks**

```python
# In Python shell
from app.workers.email_automation_tasks import send_scheduled_emails

# Trigger task
result = send_scheduled_emails.delay()
print(result.id)
```

---

## 🔍 Troubleshooting

### **Services Won't Start**

```bash
# Check if ports are in use
lsof -i:8000  # FastAPI
lsof -i:5555  # Flower
lsof -i:3000  # Frontend
lsof -i:6379  # Redis
lsof -i:5432  # PostgreSQL

# Kill processes on port
kill -9 $(lsof -t -i:8000)
```

### **Redis Connection Error**

```bash
# Check Redis status
redis-cli ping

# Start Redis
docker run -d --name oyi-redis -p 6379:6379 redis:7-alpine

# Or
redis-server
```

### **Database Connection Error**

```bash
# Check PostgreSQL
pg_isready -h localhost -p 5432

# Check connection string in .env
echo $DATABASE_URL
```

### **Import Errors**

```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall

# Check Python path
python -c "import sys; print('\n'.join(sys.path))"
```

### **Celery Tasks Not Running**

```bash
# Check Celery worker
celery -A app.workers.celery_app inspect active

# Check Celery beat schedule
celery -A app.workers.celery_app inspect scheduled

# Restart Celery
./stop_all.sh
./start_all.sh
```

---

## 📝 Common Commands

```bash
# Start all services
./start_all.sh

# Stop all services
./stop_all.sh

# Check status
./check_status.sh

# View logs
tail -f logs/*.log

# Run migrations
alembic upgrade head

# Create migration
alembic revision --autogenerate -m "description"

# Run tests
pytest -v

# Format code
black app/
isort app/

# Lint code
flake8 app/
mypy app/
```

---

## 🎯 Development Workflow

### **Daily Workflow**

```bash
# 1. Start services
./start_all.sh

# 2. Check status
./check_status.sh

# 3. Make changes to code
# (FastAPI auto-reloads)

# 4. Test changes
pytest tests/

# 5. View logs if needed
tail -f logs/FastAPI_Backend.log

# 6. Stop when done
./stop_all.sh
```

### **Testing Automation**

```bash
# 1. Start services
./start_all.sh

# 2. Open Flower
open http://localhost:5555

# 3. Trigger a task manually
# (Use API or Python shell)

# 4. Watch task execution in Flower

# 5. Check logs
tail -f logs/Celery_Worker.log
```

---

## 🚀 Production Deployment

For production, use Docker Compose:

```bash
# Build and start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop all services
docker-compose down
```

---

## 📞 Support

If you encounter issues:

1. Check logs: `tail -f logs/*.log`
2. Check status: `./check_status.sh`
3. Restart services: `./stop_all.sh && ./start_all.sh`
4. Check documentation in `/docs` folder

---

**🎉 Your Oyi Lead Generation Platform is ready to revolutionize lead generation!**

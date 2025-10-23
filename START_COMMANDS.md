# 🚀 Start All Services - Command Guide

## ✅ **OPTION 1: Use the Start Script (RECOMMENDED)**

### **Single Command to Start Everything:**
```bash
cd /home/asiphepamana/Documents/Development/Oyi\ Lead\ Generation/Oyi-backend/Oyi-leads-generation
./start-all.sh
```

**What it does:**
- ✅ Activates virtual environment
- ✅ Starts Backend (http://localhost:8000)
- ✅ Starts Celery Worker (campaigns, email, scraping queues)
- ✅ Starts Frontend (http://localhost:3000)
- ✅ Shows all process IDs
- ✅ Stops all services with Ctrl+C

---

## ✅ **OPTION 2: Manual Commands in Separate Terminals**

### **Terminal 1: Backend**
```bash
cd /home/asiphepamana/Documents/Development/Oyi\ Lead\ Generation/Oyi-backend/Oyi-leads-generation
source venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### **Terminal 2: Celery Worker**
```bash
cd /home/asiphepamana/Documents/Development/Oyi\ Lead\ Generation/Oyi-backend/Oyi-leads-generation
source venv/bin/activate
celery -A app.core.celery_app worker --loglevel=info -Q campaigns,email,scraping,celery
```

### **Terminal 3: Frontend**
```bash
cd /home/asiphepamana/Documents/Development/Oyi\ Lead\ Generation/Oyi-backend/Oyi-leads-generation/frontend
npm run dev
```

---

## ✅ **OPTION 3: Using tmux (Multiple Panes)**

### **Start with tmux:**
```bash
cd /home/asiphepamana/Documents/Development/Oyi\ Lead\ Generation/Oyi-backend/Oyi-leads-generation

# Start tmux session
tmux new-session -s oyi-dev \; \
  send-keys 'source venv/bin/activate && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000' C-m \; \
  split-window -h \; \
  send-keys 'source venv/bin/activate && celery -A app.core.celery_app worker --loglevel=info -Q campaigns,email,scraping,celery' C-m \; \
  split-window -v \; \
  send-keys 'cd frontend && npm run dev' C-m \; \
  select-pane -t 0
```

**Tmux Controls:**
- `Ctrl+B` then `%` - Split vertically
- `Ctrl+B` then `"` - Split horizontally
- `Ctrl+B` then arrow keys - Navigate panes
- `Ctrl+B` then `d` - Detach session
- `tmux attach -t oyi-dev` - Reattach to session
- `tmux kill-session -t oyi-dev` - Kill session

---

## ✅ **OPTION 4: One-Line Command (Background Processes)**

```bash
cd /home/asiphepamana/Documents/Development/Oyi\ Lead\ Generation/Oyi-backend/Oyi-leads-generation && \
source venv/bin/activate && \
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 > logs/backend.log 2>&1 & \
celery -A app.core.celery_app worker --loglevel=info -Q campaigns,email,scraping,celery > logs/celery.log 2>&1 & \
cd frontend && npm run dev > ../logs/frontend.log 2>&1 &
```

**View logs:**
```bash
# Backend logs
tail -f logs/backend.log

# Celery logs
tail -f logs/celery.log

# Frontend logs
tail -f logs/frontend.log
```

**Stop all:**
```bash
pkill -f uvicorn
pkill -f celery
pkill -f "npm run dev"
```

---

## 📊 **Service URLs:**

```
📡 Backend API:     http://localhost:8000
📚 API Docs:        http://localhost:8000/docs
📚 ReDoc:           http://localhost:8000/redoc
🎨 Frontend:        http://localhost:3000
⚙️  Celery Flower:  http://localhost:5555 (if installed)
```

---

## 🛑 **Stop All Services:**

### **If using start-all.sh:**
```bash
# Press Ctrl+C in the terminal
```

### **If running in background:**
```bash
# Kill by process name
pkill -f uvicorn
pkill -f celery
pkill -f "npm run dev"

# Or kill by PID
kill <BACKEND_PID>
kill <CELERY_PID>
kill <FRONTEND_PID>
```

### **If using tmux:**
```bash
tmux kill-session -t oyi-dev
```

---

## 🔍 **Check Running Services:**

```bash
# Check if services are running
ps aux | grep uvicorn
ps aux | grep celery
ps aux | grep "npm run dev"

# Check ports
netstat -tuln | grep 8000  # Backend
netstat -tuln | grep 3000  # Frontend
```

---

## 📝 **Create Logs Directory:**

```bash
cd /home/asiphepamana/Documents/Development/Oyi\ Lead\ Generation/Oyi-backend/Oyi-leads-generation
mkdir -p logs
```

---

## ⚙️ **Environment Variables:**

Make sure you have `.env` file configured:
```bash
# Check if .env exists
ls -la .env

# Edit if needed
nano .env
```

---

## 🚀 **Quick Start (Recommended):**

```bash
# 1. Navigate to project
cd /home/asiphepamana/Documents/Development/Oyi\ Lead\ Generation/Oyi-backend/Oyi-leads-generation

# 2. Run start script
./start-all.sh

# 3. Open browser
# - Frontend: http://localhost:3000
# - API Docs: http://localhost:8000/docs

# 4. Stop with Ctrl+C
```

---

## 📋 **Troubleshooting:**

### **Port already in use:**
```bash
# Kill process on port 8000
lsof -ti:8000 | xargs kill -9

# Kill process on port 3000
lsof -ti:3000 | xargs kill -9
```

### **Virtual environment not found:**
```bash
# Create virtual environment
python3 -m venv venv

# Install dependencies
source venv/bin/activate
pip install -r requirements.txt
```

### **Frontend dependencies not installed:**
```bash
cd frontend
npm install
```

### **Celery not starting:**
```bash
# Check Redis is running
redis-cli ping

# Start Redis if needed
sudo systemctl start redis
```

---

## ✅ **Summary:**

**Easiest Method:**
```bash
./start-all.sh
```

**Most Control:**
```
Open 3 terminals and run backend, celery, frontend separately
```

**Best for Development:**
```
Use tmux for multiple panes in one terminal
```

---

**🎉 Choose the method that works best for you!** 🚀

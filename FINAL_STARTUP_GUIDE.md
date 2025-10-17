# 🚀 FINAL STARTUP GUIDE

**Date:** October 16, 2025, 11:25 PM  
**Issue:** Login failing - Backend not running properly

---

## 🔴 **CURRENT ISSUE**

**Frontend:** Running on port 3000 ✅  
**Backend:** NOT running (FastAPI module error) ❌  
**Problem:** Login fails because backend is unreachable

---

## ✅ **SOLUTION: Start Backend with Virtual Environment**

### **The Problem:**
When you run `uvicorn app.main:app --reload`, it uses the **system Python** which doesn't have FastAPI installed.

You need to run it **inside the virtual environment** where all dependencies are installed.

---

## 🎯 **CORRECT STARTUP PROCEDURE**

### **Option 1: Use the Startup Script (Easiest)**

**In a new terminal:**
```bash
cd "/home/asiphepamana/Documents/Development/Oyi Lead Generation/Oyi-backend/Oyi-leads-generation"
./start_backend_venv.sh
```

This will:
1. Activate the virtual environment
2. Kill any stuck processes
3. Start FastAPI on port 8000

---

### **Option 2: Manual Startup (Step by Step)**

**In a new terminal:**

```bash
# 1. Navigate to project
cd "/home/asiphepamana/Documents/Development/Oyi Lead Generation/Oyi-backend/Oyi-leads-generation"

# 2. Activate virtual environment
source venv/bin/activate

# 3. You should see (venv) in your prompt
# (venv) asiphepamana@fedora:~/...

# 4. Start backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

---

## ✅ **VERIFY BACKEND IS RUNNING**

**In another terminal:**

```bash
# Test health endpoint
curl http://localhost:8000/health

# Or open in browser
xdg-open http://localhost:8000/docs
```

**Expected:** You should see the Swagger API documentation

---

## 🌐 **FRONTEND CONNECTION**

**Your frontend is configured to connect to:**
- Backend API: `http://localhost:8000`
- All API calls go to this URL

**Frontend URLs:**
- Login: `http://localhost:3000/login`
- Dashboard: `http://localhost:3000/dashboard`
- Settings: `http://localhost:3000/settings`

---

## 🧪 **TEST LOGIN**

**After starting the backend:**

1. **Open browser:** `http://localhost:3000/login`
2. **Enter credentials:**
   - Email: `support@sics.co.za` (or your email)
   - Password: Your password
3. **Click "Sign In"**
4. **Expected:** Should login successfully and redirect to dashboard

---

## 📊 **COMPLETE SERVICE STATUS**

### **What Should Be Running:**

1. **✅ Redis** - Port 6379
   ```bash
   redis-server
   ```

2. **✅ PostgreSQL** - Database
   ```bash
   # Should already be running
   sudo systemctl status postgresql
   ```

3. **✅ Celery Worker** - Background tasks
   ```bash
   cd "/home/asiphepamana/Documents/Development/Oyi Lead Generation/Oyi-backend/Oyi-leads-generation"
   source venv/bin/activate
   celery -A app.core.celery_app worker --loglevel=info
   ```

4. **✅ FastAPI Backend** - Port 8000
   ```bash
   cd "/home/asiphepamana/Documents/Development/Oyi Lead Generation/Oyi-backend/Oyi-leads-generation"
   source venv/bin/activate
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

5. **✅ Frontend** - Port 3000
   ```bash
   # Already running on port 3000
   ```

---

## 🔧 **TROUBLESHOOTING**

### **Issue: "ModuleNotFoundError: No module named 'fastapi'"**

**Cause:** Running uvicorn outside virtual environment

**Fix:**
```bash
source venv/bin/activate
# Then run uvicorn
```

### **Issue: "Login failed. Please try again."**

**Cause:** Backend not running or not reachable

**Fix:**
1. Check if backend is running: `curl http://localhost:8000/health`
2. If not, start it with venv activated
3. Check browser console for errors (F12)

### **Issue: "Connection refused"**

**Cause:** Backend not started

**Fix:** Start backend with `./start_backend_venv.sh`

---

## 📝 **QUICK START CHECKLIST**

```
□ Navigate to project directory
□ Activate virtual environment (source venv/bin/activate)
□ Start backend (uvicorn app.main:app --reload)
□ Verify backend running (curl http://localhost:8000/health)
□ Open frontend (http://localhost:3000/login)
□ Test login
```

---

## 🎯 **IMMEDIATE NEXT STEP**

**Run this command in a new terminal:**

```bash
cd "/home/asiphepamana/Documents/Development/Oyi Lead Generation/Oyi-backend/Oyi-leads-generation"
./start_backend_venv.sh
```

**Then refresh your browser and try logging in again!**

---

## ✅ **SUCCESS CRITERIA**

**You'll know it's working when:**
1. ✅ Terminal shows: "Uvicorn running on http://0.0.0.0:8000"
2. ✅ No errors in terminal
3. ✅ `curl http://localhost:8000/health` returns response
4. ✅ Login page works without "Login failed" error
5. ✅ You can login and see the dashboard

---

**🚀 START THE BACKEND NOW!**

Run: `./start_backend_venv.sh`

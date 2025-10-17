# 🚀 QUICK START TESTING GUIDE

**Date:** October 16, 2025, 10:30 PM  
**Purpose:** Get testing in 5 minutes

---

## ⚡ **FASTEST WAY TO TEST**

### **Step 1: Start Services (1 minute)**

```bash
# Make script executable
chmod +x START_SERVICES.sh

# Start all services
./START_SERVICES.sh
```

**OR manually:**
```bash
# Terminal 1
redis-server

# Terminal 2
celery -A app.core.celery_app worker --loglevel=info

# Terminal 3
uvicorn app.main:app --reload

# Terminal 4
cd frontend && npm run dev
```

---

### **Step 2: Run Health Check (30 seconds)**

```bash
# Install colorama if needed
pip install colorama redis

# Run health check
python health_check.py
```

**Expected Output:**
```
✅ Environment Variables
✅ Redis Server
✅ PostgreSQL Database
✅ FastAPI Backend
✅ React Frontend
✅ API Endpoints

🎉 ALL SYSTEMS OPERATIONAL!
```

---

### **Step 3: Test in Browser (3 minutes)**

**3.1 Open Frontend:**
```
http://localhost:5173
```

**3.2 Register/Login:**
- Click "Register"
- Create account
- Login

**3.3 Test Settings:**
- Click profile icon → Settings
- Update profile
- Save changes
- ✅ Should see success message

**3.4 Test Lead Generation:**
- Go to "Lead Generation"
- Select "Google Maps"
- Enter:
  - Business Type: "restaurants"
  - Location: "New York, NY"
  - Max Results: 5
- Click "Generate Leads"
- ✅ Should see progress bar
- ✅ Should complete in 20-30 seconds
- ✅ Should show "Successfully generated X leads"

**3.5 View Leads:**
- Go to "Leads" page
- ✅ Should see newly generated leads
- ✅ Should have source="google_maps"

---

## 🧪 **QUICK API TESTS**

### **Test 1: Health Check**
```bash
curl http://localhost:8000/docs
```
**Expected:** Swagger UI loads

### **Test 2: Login**
```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "your-email@example.com",
    "password": "your-password"
  }'
```
**Expected:** Returns access token

### **Test 3: Check Quota**
```bash
curl "http://localhost:8000/api/v1/scraping/quota" \
  -H "Authorization: Bearer YOUR_TOKEN"
```
**Expected:** Returns quota info

### **Test 4: Start Scraping**
```bash
curl -X POST "http://localhost:8000/api/v1/scraping/google-places" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "business_type": "restaurants",
    "location": "New York, NY",
    "max_results": 5
  }'
```
**Expected:** Returns task_id

---

## ✅ **WHAT TO TEST**

### **Core Features (Must Work):**
- [x] User Registration
- [x] User Login
- [x] Settings Page
- [x] Lead Generation (Google Maps)
- [x] Progress Tracking
- [x] Lead Display
- [x] Quota Management

### **Optional Features (Need API Keys):**
- [ ] LinkedIn Scraping (needs Apify)
- [ ] Facebook Scraping (needs Apify)
- [ ] AI Email Generation (needs OpenAI)
- [ ] Email Sending (needs SMTP)

---

## 🐛 **TROUBLESHOOTING**

### **Issue: Services won't start**
```bash
# Check if ports are in use
lsof -i :8000  # FastAPI
lsof -i :5173  # Frontend
lsof -i :6379  # Redis

# Kill processes if needed
kill -9 <PID>
```

### **Issue: "Cannot connect to database"**
```bash
# Check PostgreSQL
sudo systemctl status postgresql

# Restart if needed
sudo systemctl restart postgresql
```

### **Issue: "Redis connection failed"**
```bash
# Start Redis
redis-server

# Test connection
redis-cli ping
```

### **Issue: "Frontend not loading"**
```bash
cd frontend
rm -rf node_modules
npm install
npm run dev
```

---

## 📊 **SUCCESS CRITERIA**

### **Minimum Working:**
- ✅ Can register and login
- ✅ Settings page loads
- ✅ Can generate leads (Google Maps)
- ✅ Progress bar updates
- ✅ Leads save to database
- ✅ Can view leads

### **Fully Working:**
- ✅ All above +
- ✅ LinkedIn scraping works
- ✅ Facebook scraping works
- ✅ AI email generation works
- ✅ Email automation works

---

## 🎯 **TESTING CHECKLIST**

```
□ Services started
□ Health check passed
□ Can access frontend
□ Can register user
□ Can login
□ Settings page works
□ Can start lead generation
□ Progress tracking works
□ Leads saved correctly
□ Quota updates
□ No errors in console
```

---

## 📝 **REPORT TEMPLATE**

```
TESTING REPORT
==============

Date: [Date]
Tester: [Name]

Services Status:
✅ Redis: Running
✅ Celery: Running
✅ FastAPI: Running
✅ Frontend: Running

Core Features:
✅ Authentication: PASS
✅ Settings: PASS
✅ Lead Generation: PASS
✅ Progress Tracking: PASS
✅ Lead Display: PASS

Performance:
- Lead Generation (5 leads): 25 seconds
- Page Load Time: < 2 seconds
- API Response Time: < 500ms

Issues Found:
- None

Overall Status: ✅ PASS
```

---

## 🚀 **NEXT STEPS**

### **If All Tests Pass:**
1. ✅ Document any issues
2. ✅ Test with real API keys
3. ✅ Performance testing
4. ✅ User acceptance testing

### **If Tests Fail:**
1. ❌ Check logs
2. ❌ Review error messages
3. ❌ Fix issues
4. ❌ Re-test

---

**🎯 START TESTING NOW!**

1. Run `./START_SERVICES.sh`
2. Run `python health_check.py`
3. Open http://localhost:5173
4. Follow the testing steps above

**Total Time: ~5 minutes** ⚡

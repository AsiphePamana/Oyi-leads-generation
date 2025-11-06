# 🧪 HOW TO RUN REAL BACKEND TESTS

## ✅ Services Status

All required services are **RUNNING**:

- ✅ **Redis:** Running (PID 1123)
- ✅ **Celery Worker:** Running (2 workers, 30 tasks registered)
- ✅ **FastAPI:** Running on http://localhost:8000

---

## 🚀 RUN THE TEST

### **Option 1: Python Test (Recommended)**

```bash
python test_api_scraping.py
```

**What it will ask:**
1. Password for `asiphe.pamana@sics.co.za`
2. Then it will:
   - Create a scraping job
   - Monitor progress in real-time
   - Show final results
   - Display saved leads

---

### **Option 2: Manual API Test**

**Step 1: Login**
```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=asiphe.pamana@sics.co.za&password=YOUR_PASSWORD"
```

**Step 2: Create Scraping Job** (use token from Step 1)
```bash
curl -X POST "http://localhost:8000/api/v1/leads/scrape" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "marketing agencies",
    "location": "East London, South Africa",
    "max_results": 5,
    "use_apify": true
  }'
```

**Step 3: Check Status** (use job_id from Step 2)
```bash
curl -X GET "http://localhost:8000/api/v1/scraping-jobs/JOB_ID/status" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

---

## 📊 WHAT TO WATCH FOR

### **In Terminal (where you ran python test):**

```
✅ Login successful!
✅ Job created! ID: 123
[3s] RUNNING: Batch 1: Finding emails (Apify + Website + Hunter.io)...
[15s] RUNNING: Batch 1: Saving leads...
[20s] COMPLETED: Scraping complete!

📊 SUMMARY
Total Scraped:      20
Leads Created:      12
Complete Leads:     12 (email + phone)
Target Reached:     ✅ Yes
```

### **In Celery Logs (other terminal):**

Look for these messages:

```
✅ Layer 1 (Apify): Email already present for Digital Marketing Pro
🔍 Layer 2: Attempting website scraping for TechSolutions
✅ Layer 2 (Website): Email found: info@techsolutions.co.za
🔍 Layer 3: Attempting Hunter.io domain search for LocalBiz
✅ Layer 3 (Hunter.io): Email found: contact@localbiz.co.za
🔍 Verifying email: info@techsolutions.co.za
✅ Email verification: True (score: 85)
✅ Complete lead found: TechSolutions (has email + phone)
```

---

## 🎯 EXPECTED RESULTS

### **Success Indicators:**

1. **Multi-layer email finding:**
   - ✅ Some emails from Apify (Layer 1)
   - ✅ Some emails from website scraping (Layer 2)
   - ✅ Some emails from Hunter.io (Layer 3)

2. **Filtering working:**
   - ✅ Only leads with BOTH email + phone saved
   - ✅ Incomplete leads skipped

3. **Performance:**
   - ✅ ~1 minute for 5 leads
   - ✅ Async processing working

### **Final Metrics:**

For 20 businesses scraped:
- **Leads created:** 10-14 (50-70%)
- **All with:** Email + Phone ✅
- **Time:** 43-80 seconds

---

## 📝 MONITORING COMMANDS

### **Check Celery Logs:**
```bash
# In a new terminal
tail -f /path/to/celery.log
```

Or watch the terminal where Celery is running.

### **Check API Docs:**
Open browser: http://localhost:8000/docs

### **Test API Health:**
```bash
curl http://localhost:8000/health
```

---

## 🐛 TROUBLESHOOTING

### **Problem: No password works**
**Solution:** Create new super admin or reset password

### **Problem: "No module named 'httpx'"**
**Solution:** Already installed! ✅

### **Problem: Celery not picking up task**
**Solution:** Already running! Check logs

### **Problem: No leads created**
**Reason:** Normal! Small businesses often lack public emails
**Expected:** 50-70% success rate with real data

### **Problem: API connection refused**
**Solution:** 
```bash
# Check if FastAPI is running
curl http://localhost:8000/health

# If not, restart
source venv/bin/activate
uvicorn app.main:app --reload --port 8000
```

---

## ✅ SUCCESS CRITERIA

Your implementation is working if you see:

1. ✅ **Job completes** without errors
2. ✅ **Some leads saved** (even if not all 5 - 50-70% is expected)
3. ✅ **All saved leads have** email + phone
4. ✅ **Multi-layer logs** showing Apify → Website → Hunter.io
5. ✅ **Time:** Under 2 minutes

---

## 🎉 READY TO TEST!

Run this now:

```bash
python test_api_scraping.py
```

Enter your password when prompted, and watch the magic happen! 🚀

---

## 📊 NEXT STEPS AFTER TEST:

1. ✅ Review results
2. ✅ Check lead quality
3. ✅ Verify email + phone data
4. ✅ Test with different industries
5. ✅ Deploy to production

# 🧪 COMPREHENSIVE TESTING GUIDE

**Date:** October 16, 2025, 10:25 PM  
**Purpose:** Test all implementations end-to-end

---

## 📋 **PRE-TESTING CHECKLIST**

### **1. Environment Setup** ✅

**Check .env file has all required keys:**
```bash
cat .env | grep -E "OPENAI_API_KEY|APIFY_API_KEY|HUNTER_IO_API_KEY|GOOGLE_MAPS_API_KEY|REDIS_URL"
```

**Required Variables:**
```env
# Database
DATABASE_URL=postgresql://...

# Redis
REDIS_URL=redis://localhost:6379/0

# OpenAI (for AI features)
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4

# Apify (for scraping)
APIFY_API_KEY=apify_api_...
APIFY_GOOGLE_MAPS_ACTOR_ID=compass/crawler-google-places
APIFY_LINKEDIN_ACTOR_ID=apify/linkedin-profile-scraper
APIFY_FACEBOOK_ACTOR_ID=apify/facebook-pages-scraper

# Hunter.io (for email enrichment)
HUNTER_IO_API_KEY=...

# Google Maps (fallback)
GOOGLE_MAPS_API_KEY=...
```

---

### **2. Start All Services** ✅

**Option A: Use the startup script**
```bash
chmod +x START_SERVICES.sh
./START_SERVICES.sh
```

**Option B: Manual startup**
```bash
# Terminal 1: Redis
redis-server

# Terminal 2: Celery Worker
celery -A app.core.celery_app worker --loglevel=info

# Terminal 3: Celery Beat
celery -A app.core.celery_app beat --loglevel=info

# Terminal 4: FastAPI
uvicorn app.main:app --reload

# Terminal 5: Frontend
cd frontend
npm run dev
```

**Verify Services:**
```bash
# Check Redis
redis-cli ping
# Expected: PONG

# Check FastAPI
curl http://localhost:8000/docs
# Expected: Swagger UI

# Check Frontend
curl http://localhost:5173
# Expected: HTML response
```

---

## 🧪 **TEST SUITE**

### **TEST 1: Authentication & User Management** ✅

**1.1 Register New User**
```bash
# Via Frontend
1. Go to http://localhost:5173/register
2. Fill form:
   - Email: test@example.com
   - Password: Test123!@#
   - First Name: Test
   - Last Name: User
3. Click "Register"
4. Expected: Redirect to login

# Via API
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "Test123!@#",
    "first_name": "Test",
    "last_name": "User"
  }'
```

**Expected Result:**
```json
{
  "access_token": "eyJ...",
  "token_type": "bearer",
  "user": {
    "id": 1,
    "email": "test@example.com",
    "first_name": "Test"
  }
}
```

**1.2 Login**
```bash
# Via Frontend
1. Go to http://localhost:5173/login
2. Enter credentials
3. Click "Login"
4. Expected: Redirect to dashboard

# Via API
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "Test123!@#"
  }'
```

**Save the token for next tests:**
```bash
export TOKEN="your_access_token_here"
```

---

### **TEST 2: Settings Page** ✅

**2.1 View Settings**
```bash
# Via Frontend
1. Login
2. Click profile icon → Settings
3. Expected: See 4 tabs (Profile, Email, Notifications, Account)

# Via API
curl "http://localhost:8000/api/v1/settings/profile" \
  -H "Authorization: Bearer $TOKEN"
```

**2.2 Update Profile**
```bash
# Via Frontend
1. Go to Settings → Profile
2. Update phone: +1-555-0123
3. Update timezone: America/New_York
4. Click "Save Changes"
5. Expected: Success message

# Via API
curl -X PUT "http://localhost:8000/api/v1/settings/profile" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "phone": "+1-555-0123",
    "timezone": "America/New_York"
  }'
```

**2.3 Configure SMTP**
```bash
# Via Frontend
1. Go to Settings → Email Configuration
2. Fill SMTP details:
   - Host: smtp.gmail.com
   - Port: 587
   - Username: your-email@gmail.com
   - Password: your-app-password
   - Use TLS: Yes
3. Click "Test Connection"
4. Expected: "Test email sent successfully!"
5. Click "Save Settings"
```

---

### **TEST 3: Lead Scraping - Google Maps** ✅

**3.1 Start Google Maps Scraping**
```bash
# Via Frontend
1. Go to Lead Generation page
2. Select "Google Maps"
3. Enter:
   - Business Type: "restaurants"
   - Location: "New York, NY"
   - Max Results: 10
4. Click "Generate Leads"
5. Watch progress bar
6. Expected: Progress updates every 2 seconds

# Via API
curl -X POST "http://localhost:8000/api/v1/scraping/google-places" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "business_type": "restaurants",
    "location": "New York, NY",
    "max_results": 10,
    "use_apify": false
  }'
```

**Expected Response:**
```json
{
  "success": true,
  "message": "Scraping task started",
  "task_id": "abc-123-def",
  "max_results": 10,
  "status_url": "/api/v1/scraping/status/abc-123-def"
}
```

**3.2 Check Progress**
```bash
# Via API
curl "http://localhost:8000/api/v1/scraping/status/abc-123-def" \
  -H "Authorization: Bearer $TOKEN"
```

**Expected Progress:**
```json
{
  "task_id": "abc-123-def",
  "status": "in_progress",
  "current": 5,
  "total": 10,
  "message": "Enriching lead data..."
}
```

**Expected Completion:**
```json
{
  "task_id": "abc-123-def",
  "status": "completed",
  "result": {
    "success": true,
    "total_scraped": 10,
    "leads_created": 9,
    "leads_updated": 1,
    "enriched": 6
  }
}
```

**3.3 Verify Leads Saved**
```bash
# Via API
curl "http://localhost:8000/api/v1/leads?limit=10&sort_by=created_at&sort_order=desc" \
  -H "Authorization: Bearer $TOKEN"
```

**Expected:** See 9-10 new leads with source="google_maps"

---

### **TEST 4: Lead Scraping - LinkedIn** ⏳

**4.1 Start LinkedIn Scraping**
```bash
# Via Frontend
1. Go to Lead Generation page
2. Select "LinkedIn"
3. Enter:
   - Job Title: "Marketing Manager"
   - Location: "San Francisco, CA"
   - Industry: "Technology"
   - Company Size: "11-50"
   - Max Results: 10
4. Click "Generate Leads"
5. Watch progress

# Via API
curl -X POST "http://localhost:8000/api/v1/scraping/linkedin-profiles" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "job_title": "Marketing Manager",
    "location": "San Francisco, CA",
    "industry": "Technology",
    "company_size": "11-50",
    "max_results": 10
  }'
```

**Note:** Requires valid Apify API key

**Expected:** 
- Progress: "Scraping LinkedIn profiles..."
- 10 profiles found
- Leads saved with source="linkedin"

---

### **TEST 5: Lead Scraping - Facebook** ⏳

**5.1 Start Facebook Scraping**
```bash
# Via Frontend
1. Go to Lead Generation page
2. Select "Facebook"
3. Enter:
   - Query: "coffee shops"
   - Location: "Seattle, WA"
   - Max Results: 10
4. Click "Generate Leads"
5. Watch progress

# Via API
curl -X POST "http://localhost:8000/api/v1/scraping/facebook-pages" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "coffee shops",
    "location": "Seattle, WA",
    "max_results": 10
  }'
```

**Note:** Requires valid Apify API key

**Expected:**
- Progress: "Scraping Facebook pages..."
- 10 pages found
- Leads saved with source="facebook"

---

### **TEST 6: AI Email Generation** ✅

**6.1 Generate AI Email**
```bash
# Via API
curl -X POST "http://localhost:8000/api/v1/ai/generate-email" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "lead_id": 1,
    "campaign_goal": "schedule_meeting",
    "tone": "professional",
    "company_name": "Your Company",
    "company_description": "We help businesses grow",
    "value_proposition": "Save time and increase revenue"
  }'
```

**Expected Response:**
```json
{
  "success": true,
  "subject": "Quick question about [Company Name]",
  "body": "Hi [Name],\n\nI noticed...",
  "call_to_action": "Would you be open to a 15-minute call?",
  "tokens_used": 650
}
```

**Note:** Requires valid OpenAI API key

---

### **TEST 7: Email Automation** ✅

**7.1 Send Campaign Email**
```bash
# Via API (requires SMTP configured)
curl -X POST "http://localhost:8000/api/v1/campaigns/1/send" \
  -H "Authorization: Bearer $TOKEN"
```

**Expected:**
- Celery task starts
- Email sent via SMTP
- Lead status updated
- Email tracking created

---

### **TEST 8: Quota Management** ✅

**8.1 Check Quota**
```bash
# Via Frontend
1. Go to Lead Generation page
2. See quota card at top
3. Expected: Shows used/limit

# Via API
curl "http://localhost:8000/api/v1/scraping/quota" \
  -H "Authorization: Bearer $TOKEN"
```

**Expected Response:**
```json
{
  "quota_limit": 1000,
  "quota_used": 10,
  "quota_remaining": 990,
  "package": "Pro Plan"
}
```

---

### **TEST 9: Package System** ✅

**9.1 View Packages**
```bash
# Via Frontend
1. Go to Packages page
2. Expected: See available packages

# Via API
curl "http://localhost:8000/api/v1/packages" \
  -H "Authorization: Bearer $TOKEN"
```

**9.2 Request Package**
```bash
# Via Frontend
1. Click "Request Upgrade" on a package
2. Add message
3. Submit request
4. Expected: Success message

# Via API
curl -X POST "http://localhost:8000/api/v1/package-requests" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "package_id": 2,
    "message": "Need more leads"
  }'
```

---

### **TEST 10: Lead Management** ✅

**10.1 View Leads**
```bash
# Via Frontend
1. Go to Leads page
2. Expected: See table with leads
3. Test filters
4. Test sorting

# Via API
curl "http://localhost:8000/api/v1/leads?limit=20" \
  -H "Authorization: Bearer $TOKEN"
```

**10.2 Add Manual Lead**
```bash
# Via Frontend
1. Go to Manual Lead Entry
2. Fill form
3. Submit
4. Expected: Lead created

# Via API
curl -X POST "http://localhost:8000/api/v1/leads" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "company": "Test Company",
    "email": "test@company.com",
    "phone": "+1-555-0123"
  }'
```

---

## 📊 **TESTING CHECKLIST**

### **Core Features:**
- [ ] ✅ User Registration
- [ ] ✅ User Login
- [ ] ✅ Settings Page (Profile, SMTP, Notifications)
- [ ] ✅ SMTP Configuration & Test
- [ ] ✅ Lead Management (View, Add, Edit)
- [ ] ✅ Package System (View, Request)
- [ ] ✅ Quota Management

### **Lead Scraping:**
- [ ] ✅ Google Maps Scraping
- [ ] ⏳ LinkedIn Scraping (needs Apify key)
- [ ] ⏳ Facebook Scraping (needs Apify key)
- [ ] ✅ Progress Tracking
- [ ] ✅ Lead Enrichment
- [ ] ✅ Duplicate Detection

### **AI Features:**
- [ ] ⏳ AI Email Generation (needs OpenAI key)
- [ ] ⏳ Follow-up Generation
- [ ] ⏳ Response Analysis
- [ ] ⏳ Email Variations

### **Email Automation:**
- [ ] ⏳ Campaign Sending (needs SMTP)
- [ ] ⏳ Auto Follow-ups
- [ ] ⏳ Email Tracking

---

## 🐛 **COMMON ISSUES & FIXES**

### **Issue 1: "Celery worker not responding"**
**Fix:**
```bash
# Kill existing workers
pkill -f celery

# Restart worker
celery -A app.core.celery_app worker --loglevel=info
```

### **Issue 2: "Redis connection failed"**
**Fix:**
```bash
# Check if Redis is running
redis-cli ping

# If not, start it
redis-server
```

### **Issue 3: "API key not configured"**
**Fix:**
```bash
# Check .env file
cat .env | grep API_KEY

# Add missing keys
echo "OPENAI_API_KEY=your_key" >> .env
echo "APIFY_API_KEY=your_key" >> .env
```

### **Issue 4: "Database connection error"**
**Fix:**
```bash
# Check PostgreSQL is running
sudo systemctl status postgresql

# Test connection
psql -U oyi_leads_user -d oyi_leads_db -h localhost
```

### **Issue 5: "Frontend not loading"**
**Fix:**
```bash
cd frontend
npm install
npm run dev
```

---

## 📈 **PERFORMANCE BENCHMARKS**

### **Expected Performance:**

| Feature | Expected Time | Success Rate |
|---------|--------------|--------------|
| User Login | < 1 second | 100% |
| Settings Update | < 2 seconds | 100% |
| Google Maps (10 leads) | 20-40 seconds | 95% |
| LinkedIn (10 leads) | 60-120 seconds | 90% |
| Facebook (10 leads) | 40-75 seconds | 90% |
| AI Email Generation | 3-5 seconds | 95% |
| Email Sending | 2-3 seconds/email | 98% |

---

## ✅ **SUCCESS CRITERIA**

### **All Tests Pass:**
- ✅ User can register and login
- ✅ Settings page loads and saves
- ✅ SMTP configuration works
- ✅ Google Maps scraping works
- ✅ Progress tracking updates
- ✅ Leads save to database
- ✅ Quota updates correctly
- ✅ No errors in console

### **Optional (with API keys):**
- ⏳ LinkedIn scraping works
- ⏳ Facebook scraping works
- ⏳ AI email generation works
- ⏳ Email automation works

---

## 📝 **TEST RESULTS TEMPLATE**

```
TEST RESULTS - [Date]
=====================

Environment:
- OS: Linux
- Python: 3.x
- Node: 18.x
- Redis: Running
- PostgreSQL: Running

Core Features:
✅ Authentication: PASS
✅ Settings: PASS
✅ Lead Management: PASS
✅ Package System: PASS

Lead Scraping:
✅ Google Maps: PASS (10 leads in 35s)
⏳ LinkedIn: SKIP (no API key)
⏳ Facebook: SKIP (no API key)

AI Features:
⏳ Email Generation: SKIP (no API key)

Email Automation:
⏳ Campaign Sending: SKIP (no SMTP)

Overall Status: ✅ CORE FEATURES WORKING
```

---

## 🚀 **NEXT STEPS AFTER TESTING**

### **If All Tests Pass:**
1. ✅ Mark features as production-ready
2. ✅ Deploy to staging environment
3. ✅ Conduct user acceptance testing
4. ✅ Prepare for production deployment

### **If Tests Fail:**
1. ❌ Document errors
2. ❌ Check logs for details
3. ❌ Fix issues
4. ❌ Re-run tests

---

**🎯 START TESTING NOW!**

Run the services and begin with TEST 1! ✨

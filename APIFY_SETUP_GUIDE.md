# 🚀 APIFY SETUP GUIDE - Lead Generation

## ✅ **CHANGES MADE:**

Changed default scraping method from Google Places API to **Apify** for more reliable results.

**File Modified:** `app/api/v1/lead_scraping_v2.py`
- Line 35: `use_apify: bool = True` (was `False`)

---

## 📋 **WHAT YOU NEED:**

### **1. Apify Account & API Key**
### **2. Celery Worker Running**
### **3. Redis Configured**
### **4. User Quota Fixed**

---

## 🔧 **STEP-BY-STEP SETUP:**

### **Step 1: Create Apify Account**

1. **Go to:** https://apify.com/
2. **Sign Up** (Free tier available)
3. **Free Tier Includes:**
   - $5 free credit
   - ~20,000 scraping operations
   - Perfect for testing!

---

### **Step 2: Get API Token**

1. **Login to Apify**
2. **Go to:** Settings → Integrations
3. **Copy your API Token**
   - Format: `apify_api_xxxxxxxxxxxxxxxxxxxxx`

---

### **Step 3: Get Google Maps Actor ID**

The app uses Apify's Google Maps Scraper actor.

**Recommended Actor:**
- **Name:** Google Maps Scraper
- **URL:** https://apify.com/nwua/google-maps-scraper
- **Actor ID:** `nwua/google-maps-scraper`

**Alternative (Official):**
- **Name:** Google Maps Places Scraper
- **URL:** https://apify.com/compass/google-maps-scraper
- **Actor ID:** `compass/google-maps-scraper`

---

### **Step 4: Add Environment Variables to Render**

**Go to:** Render Dashboard → oyi-backend-v2r6 → Environment

**Add these variables:**

```bash
# Apify Configuration
APIFY_API_KEY=apify_api_xxxxxxxxxxxxxxxxxxxxx
APIFY_GOOGLE_MAPS_ACTOR_ID=nwua/google-maps-scraper

# Redis (for Celery)
REDIS_URL=redis://your-redis-url
CELERY_BROKER_URL=redis://your-redis-url
CELERY_RESULT_BACKEND=redis://your-redis-url
```

**Save and wait for auto-redeploy (2-3 minutes)**

---

### **Step 5: Create Celery Worker Service**

**On Render Dashboard:**

1. **Click:** "New +" → "Background Worker"

2. **Configure:**
   ```
   Name: oyi-celery-worker
   Environment: Same as oyi-backend-v2r6
   Region: Same as backend
   Branch: main
   Root Directory: (leave empty)
   ```

3. **Build Command:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Start Command:**
   ```bash
   celery -A app.workers.celery_app worker --loglevel=info --concurrency=2
   ```

5. **Instance Type:**
   - Starter ($7/month) - Recommended
   - OR Free (limited, may timeout)

6. **Environment Variables:**
   Copy ALL environment variables from `oyi-backend-v2r6`:
   - `DATABASE_URL`
   - `REDIS_URL`
   - `CELERY_BROKER_URL`
   - `APIFY_API_KEY`
   - `APIFY_GOOGLE_MAPS_ACTOR_ID`
   - All other env vars

7. **Click:** "Create Background Worker"

---

### **Step 6: Add Redis (if not already configured)**

**On Render Dashboard:**

1. **Click:** "New +" → "Redis"

2. **Configure:**
   ```
   Name: oyi-redis
   Region: Same as backend
   Plan: Free (25MB) or Starter ($7/month for 256MB)
   ```

3. **Click:** "Create Redis"

4. **Copy the Internal Redis URL:**
   ```
   redis://red-xxxxx:6379
   ```

5. **Add to Backend & Worker Environment:**
   ```bash
   REDIS_URL=redis://red-xxxxx:6379
   CELERY_BROKER_URL=redis://red-xxxxx:6379
   CELERY_RESULT_BACKEND=redis://red-xxxxx:6379
   ```

---

### **Step 7: Fix User Quotas**

**On Render Shell (oyi-backend-v2r6):**

```python
python << 'EOF'
import sys
sys.path.insert(0, '/app')
from app.core.database import SessionLocal
from app.models.package_request import PackageRequest, RequestStatus

db = SessionLocal()
requests = db.query(PackageRequest).filter(PackageRequest.status == RequestStatus.APPROVED).all()

print(f"Found {len(requests)} approved requests\n")

for req in requests:
    if req.user.user_organizations:
        org = req.user.user_organizations[0].organization
        print(f"User: {req.user.email}")
        print(f"  Before: Quota = {org.lead_generation_limit}")
        
        org.package_id = req.package_id
        org.lead_generation_limit = req.package.lead_generation_limit
        org.email_sending_limit = req.package.email_sending_limit
        db.commit()
        
        print(f"  After:  Quota = {org.lead_generation_limit}")
        print(f"  ✅ FIXED!\n")

db.close()
print("✅ All done!")
EOF
```

---

### **Step 8: Verify Celery Worker is Running**

**Check Worker Logs:**

Render Dashboard → oyi-celery-worker → Logs

**Should see:**
```
 -------------- celery@oyi-celery-worker v5.x.x
---- **** ----- 
--- * ***  * -- Linux-...
-- * - **** --- 
- ** ---------- [config]
- ** ---------- .> app:         app.workers.celery_app
- ** ---------- .> transport:   redis://red-xxxxx:6379
- ** ---------- .> results:     redis://red-xxxxx:6379
- *** --- * --- .> concurrency: 2 (prefork)
-- ******* ---- .> task events: OFF
--- ***** ----- 
 -------------- [queues]
                .> celery           exchange=celery(direct) key=celery

[tasks]
  . app.workers.scraping_tasks.scrape_google_places_task
  . app.workers.scraping_tasks.scrape_linkedin_profiles_task
  . app.workers.scraping_tasks.scrape_facebook_pages_task
  ...

[INFO/MainProcess] Connected to redis://red-xxxxx:6379
[INFO/MainProcess] mingle: searching for neighbors
[INFO/MainProcess] mingle: all alone
[INFO/MainProcess] celery@oyi-celery-worker ready.
```

**If you see this, Celery is working!** ✅

---

### **Step 9: Deploy Backend Changes**

**Commit and push the changes:**

```bash
cd "/home/asiphepamana/Documents/Development/Oyi Lead Generation/Oyi-backend/Oyi-leads-generation"

git add app/api/v1/lead_scraping_v2.py app/api/v1/super_admin.py app/api/v1/api.py app/main.py app/fix_quotas.py

git commit -m "Fix: Use Apify by default for lead generation

- Changed use_apify default to True
- Fixed super admin packages endpoint (use to_dict())
- Removed duplicate router registration
- Added CORS exception handlers
- Added quota fix script

This enables reliable lead scraping using Apify instead of Google Places API."

git push origin main
```

**Wait for Render to deploy (2-3 minutes)**

---

### **Step 10: Test Lead Generation**

1. **Go to:** https://oyi-frontend-v2r6.onrender.com/lead-generation

2. **Enter:**
   - Business Type: `Plumbers`
   - Location: `East London`
   - Number of Leads: `3`

3. **Click:** "Generate Leads"

4. **Expected Behavior:**
   ```
   ⏳ Generating Leads...
   📊 0%
   
   → Task started! Scraping leads...
   
   📊 33%
   → Scraping Google Places with Apify...
   
   📊 66%
   → Enriching lead data...
   
   📊 100%
   → Saving leads to database...
   
   ✅ 3 leads generated successfully!
   ```

5. **Check Leads:**
   - Go to: Leads page
   - Should see 3 new plumber leads from East London
   - Each with: Name, Company, Phone, Address, etc.

---

## 📊 **HOW IT WORKS:**

### **Apify Scraping Flow:**

```
1. User clicks "Generate Leads"
   ↓
2. Frontend → Backend: POST /api/v1/scraping/google-places
   {
     "business_type": "Plumbers",
     "location": "East London",
     "max_results": 3,
     "use_apify": true  ← Now default!
   }
   ↓
3. Backend checks quota (must be > 0)
   ↓
4. Backend starts Celery task: scrape_google_places_task.delay()
   ↓
5. Celery worker picks up task
   ↓
6. Worker calls: get_scraper(use_apify=True)
   ↓
7. ApifyGooglePlacesScraper.search_places()
   ↓
8. Apify API:
   - Starts Google Maps scraper actor
   - Searches "Plumbers in East London"
   - Extracts: Name, Phone, Address, Website, Rating, etc.
   - Returns results (takes 30-120 seconds)
   ↓
9. Enrichment service adds emails (if possible)
   ↓
10. Saves leads to database
   ↓
11. Returns success to frontend
```

---

## 💰 **APIFY PRICING:**

### **Free Tier:**
- $5 credit
- ~20,000 operations
- Perfect for testing
- **Enough for ~400 leads**

### **Paid Plans:**
- **Starter:** $49/month
  - $49 credit included
  - ~196,000 operations
  - **~3,900 leads/month**

- **Team:** $499/month
  - $499 credit included
  - ~1,996,000 operations
  - **~39,900 leads/month**

### **Cost Per Lead:**
- ~$0.0125 per lead (1.25 cents)
- For 500 leads/month: **~$6.25/month**

**Much cheaper than Google Maps API!**

---

## 🔍 **TROUBLESHOOTING:**

### **Issue: "Task stuck at 0%"**

**Check:**
1. Is Celery worker running?
   - Render Dashboard → oyi-celery-worker → Logs
   - Should see "celery@... ready"

2. Is Redis connected?
   - Worker logs should show "Connected to redis://..."

3. Is APIFY_API_KEY set?
   - Render Dashboard → oyi-backend-v2r6 → Environment
   - Check if `APIFY_API_KEY` exists

### **Issue: "Apify actor run failed"**

**Check:**
1. Is API key valid?
   - Test at: https://apify.com/account/integrations

2. Do you have credit?
   - Check: https://apify.com/account/billing

3. Is actor ID correct?
   - Should be: `nwua/google-maps-scraper`

### **Issue: "No quota available"**

**Fix:**
Run the quota fix script (Step 7 above)

### **Issue: "Celery worker not starting"**

**Check:**
1. Are all environment variables copied from backend?
2. Is Redis URL correct?
3. Check worker logs for errors

---

## ✅ **VERIFICATION CHECKLIST:**

### **Backend:**
- [ ] APIFY_API_KEY added to environment
- [ ] APIFY_GOOGLE_MAPS_ACTOR_ID added
- [ ] Redis configured (REDIS_URL set)
- [ ] Celery worker service created
- [ ] Worker is running (check logs)
- [ ] User quota fixed (> 0)
- [ ] Code deployed (use_apify = True)

### **Frontend:**
- [ ] VITE_API_URL fixed (no /api/v1 duplicate)
- [ ] Browser cache cleared

### **Testing:**
- [ ] Quota shows 500 (not 0)
- [ ] Lead generation starts
- [ ] Progress bar moves (0% → 100%)
- [ ] Leads appear in database
- [ ] Success message shown

---

## 🎯 **FINAL SETUP SUMMARY:**

| Component | Status | Action |
|-----------|--------|--------|
| Apify API Key | ⏳ | Get from apify.com |
| Redis | ⏳ | Create on Render |
| Celery Worker | ⏳ | Create Background Worker |
| User Quota | ⏳ | Run fix script |
| Code Changes | ✅ | Already done! |

**Complete the ⏳ items and lead generation will work!** 🚀

---

## 📞 **NEED HELP?**

**Apify Support:**
- Docs: https://docs.apify.com/
- Support: support@apify.com

**Render Support:**
- Docs: https://render.com/docs
- Support: https://render.com/support

---

**Start with Step 1 (Create Apify account) and work through each step!** 🎉

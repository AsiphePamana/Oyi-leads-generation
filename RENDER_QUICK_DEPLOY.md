# ⚡ QUICK RENDER DEPLOYMENT - ACTION REQUIRED

**Created:** Nov 7, 2025, 00:30  
**Priority:** 🚨 CRITICAL - Read Before Deploying

---

## 🚨 **IMPORTANT: WEB CRAWLER REQUIRES CONFIGURATION**

Your commit `7592444` includes web scraping features that **WILL NOT WORK** on Render without configuration.

---

## ⚠️ **THE ISSUE:**

Your code uses **Selenium + Chrome** for web scraping:

```python
# app/services/lead_scraping_service.py
from selenium import webdriver
self.driver = webdriver.Chrome(options=chrome_options)  # ❌ WILL FAIL ON RENDER
```

**Render's default environment doesn't have Chrome installed.**

---

## ✅ **THE SOLUTION (EASY):**

Use **Apify** instead of Selenium. It's already in your code!

---

## 🚀 **DEPLOYMENT STEPS:**

### **STEP 1: Get Apify API Key (5 minutes)**

1. Go to https://apify.com/sign-up
2. Sign up (free trial available)
3. Go to https://console.apify.com/account/integrations
4. Copy your API Token

### **STEP 2: Configure Render Environment (2 minutes)**

1. Go to https://dashboard.render.com
2. Find your **Backend Service**
3. Click **Environment**
4. Add these variables:

```
APIFY_API_KEY = apify_api_xxxxxxxxxxxxxxxxxxxxx
SCRAPING_ENABLED = true
APIFY_GOOGLE_MAPS_ACTOR_ID = nwua9Gu5YrADL7ZDj
```

Optional (for email enrichment):
```
HUNTER_IO_API_KEY = your_hunter_key
```

### **STEP 3: Deploy (1 minute)**

```bash
git push origin main
```

Or on Render Dashboard:
- Click "Manual Deploy" → "Deploy latest commit"

### **STEP 4: Test (3 minutes)**

1. Login to your frontend
2. Go to **Lead Generation** page
3. Create a scraping job:
   - Search: "restaurants"
   - Location: "New York"
   - Max Results: 10
4. Verify leads are created

---

## 📋 **ENVIRONMENT VARIABLES CHECKLIST:**

### **REQUIRED:**

```bash
✅ APIFY_API_KEY             # Get from https://apify.com
✅ SCRAPING_ENABLED=true     # Enable scraping features
```

### **RECOMMENDED:**

```bash
✅ HUNTER_IO_API_KEY         # For email enrichment (optional)
✅ APIFY_GOOGLE_MAPS_ACTOR_ID=nwua9Gu5YrADL7ZDj
```

### **OPTIONAL:**

```bash
APIFY_API_KEY_SECONDARY      # Backup key if primary quota exceeded
LINKEDIN_SCRAPING_ENABLED=true
FACEBOOK_SCRAPING_ENABLED=true
SCRAPING_REQUESTS_PER_MINUTE=30
SCRAPING_REQUESTS_PER_HOUR=500
SCRAPING_REQUESTS_PER_DAY=2000
```

---

## 💰 **COSTS:**

### **Apify Pricing:**
- **Free Trial:** ~500 scrapes
- **Starter:** $49/month (~5,000 scrapes)
- **Business:** $499/month (~50,000 scrapes)

### **Hunter.io Pricing (Optional):**
- **Free:** 50 email searches/month
- **Starter:** $49/month (1,000 searches)

---

## ❌ **WHAT NOT TO DO:**

### **DON'T try to install Chrome on Render Free tier**
- ❌ Requires 1GB+ RAM (Free tier has 512MB)
- ❌ Complex build scripts
- ❌ Long deployment times
- ❌ May still fail

### **DON'T deploy without Apify key**
- ❌ Scraping will fail silently
- ❌ Users won't be able to generate leads
- ❌ Error logs will fill up

---

## 📊 **COMPARISON:**

| Approach | Setup Time | Cost | Reliability | Render Compatibility |
|----------|-----------|------|-------------|---------------------|
| **Apify** ⭐ | 5 min | $49/mo | High | ✅ Perfect |
| **Selenium + Chrome** | 2+ hours | $25/mo | Medium | ⚠️ Requires config |
| **httpx only** | 0 min | $0 | Low | ✅ Works |

---

## 🎯 **RECOMMENDED: USE APIFY**

**Why:**
- ✅ Works immediately on Render (no Chrome needed)
- ✅ Handles proxy rotation automatically
- ✅ Anti-bot detection built-in
- ✅ More reliable than Selenium
- ✅ Faster scraping
- ✅ Better data quality

**Your code already supports it!**

---

## 🔧 **RENDER SERVICE CONFIGURATION:**

### **Backend Service:**

**Environment:**
```
APIFY_API_KEY=apify_api_xxxxx
SCRAPING_ENABLED=true
DATABASE_URL=postgresql://...
REDIS_URL=redis://...
(all other existing variables)
```

**Build Command:**
```bash
pip install -r requirements.txt
```

**Start Command:**
```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

### **Celery Worker Service:**

**Environment:**
```
(Same as backend - Render can share environment)
```

**Start Command:**
```bash
celery -A app.core.celery_app worker --loglevel=info -Q campaigns,email,scraping,celery
```

---

## ✅ **DEPLOYMENT READINESS:**

### **Already Done:** ✅
- [x] Code supports Apify
- [x] Dependencies in requirements.txt
- [x] Campaign fixes included
- [x] Tests passed

### **You Need To Do:** ⏳
- [ ] Get Apify API key
- [ ] Add APIFY_API_KEY to Render environment
- [ ] Deploy to Render
- [ ] Test scraping job

**Estimated Time:** 10 minutes total

---

## 🎬 **FINAL CHECKLIST:**

Before deploying:

```bash
# 1. Get API keys
[ ] Apify API key from https://apify.com
[ ] Hunter.io key (optional) from https://hunter.io

# 2. Configure Render
[ ] Add APIFY_API_KEY to environment
[ ] Add SCRAPING_ENABLED=true
[ ] Verify other environment variables

# 3. Deploy
[ ] git push origin main
[ ] OR click "Manual Deploy" on Render

# 4. Verify
[ ] Backend starts successfully
[ ] Celery worker starts successfully
[ ] Create test scraping job
[ ] Verify leads are generated
[ ] Check campaign fixes work (no duplicate emails)
```

---

## 📞 **NEED HELP?**

**Error: "Apify API key not configured"**
- Solution: Add APIFY_API_KEY to Render environment

**Error: "Selenium WebDriverException"**
- Solution: Selenium is trying to run. Set APIFY_API_KEY to use Apify instead

**Error: "ChromeDriver not found"**
- Solution: Same as above - use Apify, not Selenium

**Scraping jobs fail:**
- Check Apify quota: https://console.apify.com
- Verify API key is correct
- Check Celery worker logs on Render

---

## 🎉 **YOU'RE READY!**

**Next Steps:**
1. Get Apify API key (5 min)
2. Add to Render environment (2 min)
3. Deploy (1 min)
4. Test (3 min)

**Total Time:** 11 minutes  
**Difficulty:** Easy ⭐  
**Success Rate:** High ✅

---

**DEPLOY NOW! Everything else is already configured correctly.** 🚀

For detailed information, see: `RENDER_WEBCRAWLER_DEPLOYMENT_GUIDE.md`

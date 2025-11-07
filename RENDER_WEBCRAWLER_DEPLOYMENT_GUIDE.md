# 🚨 RENDER DEPLOYMENT GUIDE: WEB CRAWLER CONFIGURATION

**Date:** Nov 7, 2025, 00:30  
**Status:** ⚠️ **REQUIRES ADDITIONAL CONFIGURATION**

---

## ⚠️ **CRITICAL ISSUE IDENTIFIED:**

Your web crawler implementation uses **Selenium with Chrome**, which **WILL FAIL** on Render's default environment unless properly configured.

---

## 🔍 **ISSUE ANALYSIS:**

### **What's Using Selenium:**

**File:** `app/services/lead_scraping_service.py` (Lines 13-18, 265-272)

```python
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

# Later in code:
chrome_options = Options()
chrome_options.add_argument("--headless")
chrome_options.add_argument("--no-sandbox")
chrome_options.add_argument("--disable-dev-shm-usage")

self.driver = webdriver.Chrome(options=chrome_options)
```

### **Why This Will Fail on Render:**

1. **No Chrome/Chromium installed** - Render's default environment doesn't have Chrome
2. **No ChromeDriver** - The Selenium WebDriver binary is missing
3. **System dependencies missing** - Chrome requires system libraries

---

## 📊 **SCRAPING ARCHITECTURE:**

Your application has a **3-layer** scraping approach:

```
Layer 1: Apify API (Google Maps, LinkedIn, Facebook)
         ↓ (If Apify fails or disabled)
Layer 2: Direct Selenium Scraping (requires Chrome)
         ↓ (For email enrichment)
Layer 3: Website Scraping (httpx + BeautifulSoup) ✅ WORKS ON RENDER
         ↓ (For email verification)
Layer 4: Hunter.io API ✅ WORKS ON RENDER
```

**✅ Layers 3 & 4 work fine** (httpx, BeautifulSoup, API calls)  
**⚠️ Layer 2 requires special configuration** (Selenium + Chrome)  
**✅ Layer 1 works fine** (Apify is external API)

---

## 🛠️ **SOLUTION OPTIONS:**

### **OPTION 1: Use Apify Only (RECOMMENDED for Render)** ⭐

**Disable Selenium scraping and rely on Apify + Website scraping**

**Pros:**
- ✅ Works immediately on Render
- ✅ No system dependencies
- ✅ More reliable (Apify handles proxy rotation, anti-bot)
- ✅ Faster deployment

**Cons:**
- ❌ Requires Apify API key (paid service)
- ❌ API quota limits

**Implementation:**
Set environment variable on Render:
```bash
SCRAPING_ENABLED=false
# OR use Apify
APIFY_API_KEY=your_apify_key_here
```

---

### **OPTION 2: Install Chrome on Render (COMPLEX)** 

**Configure Render to install Chrome/Chromium**

**Pros:**
- ✅ Full scraping capabilities
- ✅ No external API costs

**Cons:**
- ❌ Complex setup
- ❌ Requires build script
- ❌ Longer deployment times
- ❌ More resource usage
- ❌ May hit Render's memory limits

**Implementation:**
Create build script (see below)

---

### **OPTION 3: Hybrid Approach (BALANCED)** ⭐⭐

**Use Apify as primary, fallback to httpx scraping**

**Pros:**
- ✅ Works on Render immediately
- ✅ Cost-effective (use Apify for bulk, httpx for enrichment)
- ✅ No Chrome dependencies

**Cons:**
- ❌ Still requires Apify for lead generation

**Implementation:**
- Enable Apify for lead generation (Layer 1)
- Disable Selenium scraping (Layer 2)
- Keep httpx website scraping (Layer 3)
- Keep Hunter.io verification (Layer 4)

---

## 🚀 **RECOMMENDED DEPLOYMENT STRATEGY:**

### **STEP 1: Configure Environment Variables on Render**

Navigate to: **Render Dashboard → Your Backend Service → Environment**

```bash
# REQUIRED: Enable/Disable Scrapers
SCRAPING_ENABLED=true                    # Enable scraping features
APIFY_API_KEY=your_apify_api_key         # Get from https://apify.com

# OPTIONAL: Email Enrichment
HUNTER_IO_API_KEY=your_hunter_key        # Get from https://hunter.io

# OPTIONAL: Additional Scrapers
APIFY_API_KEY_SECONDARY=backup_key       # Fallback if primary quota exceeded
LINKEDIN_SCRAPING_ENABLED=true           # Enable LinkedIn scraping via Apify
FACEBOOK_SCRAPING_ENABLED=true           # Enable Facebook scraping via Apify

# Rate Limits
SCRAPING_REQUESTS_PER_MINUTE=30
SCRAPING_REQUESTS_PER_HOUR=500
SCRAPING_REQUESTS_PER_DAY=2000
```

### **STEP 2: Disable Selenium Scraping (Temporary)**

**Option A: Environment Variable (Quick Fix)**

Add to Render environment:
```bash
USE_SELENIUM=false
```

**Option B: Code Change (Better)**

Modify `app/services/lead_scraping_service.py` to skip Selenium if Chrome not available:

```python
def _init_driver(self):
    """Initialize Chrome driver only if available"""
    try:
        chrome_options = Options()
        chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        
        self.driver = webdriver.Chrome(options=chrome_options)
        return True
    except Exception as e:
        logger.warning(f"Chrome not available: {e}. Falling back to API scraping.")
        self.driver = None
        return False
```

### **STEP 3: Deploy to Render**

```bash
git push origin main
```

Then on Render Dashboard:
- Click "Manual Deploy" → "Deploy latest commit"
- Monitor logs for any errors

---

## 🔧 **IF YOU NEED SELENIUM ON RENDER (ADVANCED):**

### **Create `render-build.sh`:**

```bash
#!/bin/bash
set -e

echo "📦 Installing Python dependencies..."
pip install -r requirements.txt

echo "🌐 Installing Chrome and ChromeDriver..."

# Install Chrome dependencies
apt-get update
apt-get install -y \
    wget \
    gnupg \
    ca-certificates \
    fonts-liberation \
    libasound2 \
    libatk-bridge2.0-0 \
    libatk1.0-0 \
    libatspi2.0-0 \
    libcups2 \
    libdbus-1-3 \
    libdrm2 \
    libgbm1 \
    libgtk-3-0 \
    libnspr4 \
    libnss3 \
    libwayland-client0 \
    libxcomposite1 \
    libxdamage1 \
    libxfixes3 \
    libxkbcommon0 \
    libxrandr2 \
    xdg-utils

# Install Chrome
wget -q https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb
apt-get install -y ./google-chrome-stable_current_amd64.deb
rm google-chrome-stable_current_amd64.deb

# Install ChromeDriver
CHROME_VERSION=$(google-chrome --version | awk '{print $3}' | cut -d. -f1)
wget -q https://chromedriver.storage.googleapis.com/LATEST_RELEASE_${CHROME_VERSION}
CHROMEDRIVER_VERSION=$(cat LATEST_RELEASE_${CHROME_VERSION})
wget -q https://chromedriver.storage.googleapis.com/${CHROMEDRIVER_VERSION}/chromedriver_linux64.zip
unzip -o chromedriver_linux64.zip
chmod +x chromedriver
mv chromedriver /usr/local/bin/
rm chromedriver_linux64.zip LATEST_RELEASE_${CHROME_VERSION}

echo "✅ Chrome and ChromeDriver installed successfully"
```

### **Make it executable:**

```bash
chmod +x render-build.sh
git add render-build.sh
git commit -m "Add Render build script for Chrome installation"
git push origin main
```

### **Configure Render Build Command:**

In Render Dashboard → Settings → Build & Deploy:

**Build Command:**
```bash
./render-build.sh
```

**⚠️ WARNING:** This will significantly increase build time (3-5 minutes) and memory usage.

---

## 📋 **DEPLOYMENT CHECKLIST:**

### **Pre-Deployment:**

- [ ] Decide on scraping strategy (Apify vs Selenium vs Hybrid)
- [ ] Get Apify API key if using Apify: https://apify.com
- [ ] Get Hunter.io API key if using enrichment: https://hunter.io
- [ ] Set environment variables on Render
- [ ] Test locally with same configuration

### **Render Configuration:**

#### **Environment Variables:**

```bash
# Core Settings
SCRAPING_ENABLED=true
APIFY_API_KEY=apify_api_xxxxxxxxxxxxx
HUNTER_IO_API_KEY=hunter_api_xxxxxxxxxx

# Optional
APIFY_GOOGLE_MAPS_ACTOR_ID=nwua9Gu5YrADL7ZDj
LINKEDIN_SCRAPING_ENABLED=true
FACEBOOK_SCRAPING_ENABLED=true
SCRAPING_REQUESTS_PER_MINUTE=30
```

#### **Build Command (if NOT using Selenium):**

```bash
pip install -r requirements.txt
```

#### **Build Command (if using Selenium):**

```bash
./render-build.sh
```

#### **Start Command:**

```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

---

## 🧪 **POST-DEPLOYMENT TESTING:**

### **Test 1: Check if scraping is available**

```bash
curl https://your-backend.onrender.com/api/v1/scraping/status
```

**Expected Response:**
```json
{
  "scraping_enabled": true,
  "apify_configured": true,
  "selenium_available": false,  // false if using Apify-only
  "hunter_configured": true
}
```

### **Test 2: Create a test scraping job**

Login to frontend and:
1. Go to Lead Generation page
2. Create a scraping job with:
   - **Search Query:** "restaurants"
   - **Location:** "New York"
   - **Source:** "Google Maps"
   - **Max Results:** 10

3. Watch the job progress
4. Check if leads are created

### **Test 3: Verify enrichment works**

Check if scraped leads have:
- ✅ Business name
- ✅ Address
- ✅ Phone number
- ✅ Website (if available)
- ✅ Email (if enrichment is enabled)

---

## 🐛 **TROUBLESHOOTING:**

### **Error: "ChromeDriver not found"**

**Cause:** Selenium trying to run without Chrome installed

**Solution:**
```bash
# Option 1: Disable Selenium
SCRAPING_ENABLED=false

# Option 2: Install Chrome (use render-build.sh)
```

### **Error: "selenium.common.exceptions.WebDriverException"**

**Cause:** Chrome requires system libraries

**Solution:**
Ensure all dependencies in `render-build.sh` are installed

### **Error: "Memory limit exceeded"**

**Cause:** Chrome uses significant memory

**Solution:**
1. Upgrade Render plan (need at least 1GB RAM)
2. Or disable Selenium and use Apify

### **Error: "Apify API quota exceeded"**

**Cause:** Too many scraping requests

**Solution:**
```bash
# Add secondary API key
APIFY_API_KEY_SECONDARY=backup_key

# Reduce rate limits
SCRAPING_REQUESTS_PER_MINUTE=15
SCRAPING_REQUESTS_PER_HOUR=200
```

---

## 💰 **COST ANALYSIS:**

### **Apify Costs:**

| Plan | Price | Requests/Month | Best For |
|------|-------|---------------|----------|
| **Free** | $0 | ~500 scrapes | Testing |
| **Starter** | $49/mo | ~5,000 scrapes | Small business |
| **Business** | $499/mo | ~50,000 scrapes | Medium business |

**Cost per lead:** ~$0.01 - $0.10 depending on volume

### **Render Costs (if using Selenium):**

| Plan | RAM | Price | Can Run Chrome? |
|------|-----|-------|-----------------|
| **Free** | 512MB | $0 | ❌ No (too little RAM) |
| **Starter** | 1GB | $7/mo | ⚠️ Barely |
| **Standard** | 2GB | $25/mo | ✅ Yes |
| **Pro** | 4GB | $85/mo | ✅ Yes (recommended) |

### **Recommended Approach:**

**For Most Users:** 
- Apify Starter ($49/mo) + Render Free/Starter ($0-$7/mo)
- **Total:** ~$49-56/mo
- ✅ Reliable, fast, no Chrome headaches

**For High Volume:**
- Apify Business ($499/mo) + Render Standard ($25/mo)
- **Total:** ~$524/mo
- ✅ Can handle 1000s of leads/day

---

## 📝 **RECOMMENDED ACTION PLAN:**

### **PHASE 1: Deploy with Apify (NOW)** ⭐

1. **Get Apify API Key:** https://apify.com/sign-up
2. **Add to Render Environment:**
   ```bash
   APIFY_API_KEY=your_key_here
   SCRAPING_ENABLED=true
   ```
3. **Deploy:** `git push origin main`
4. **Test:** Create a scraping job from frontend

**Timeline:** 10 minutes  
**Risk:** LOW  
**Cost:** $49/mo (Apify Starter)

---

### **PHASE 2: Add Email Enrichment (OPTIONAL)**

1. **Get Hunter.io API Key:** https://hunter.io/users/sign_up
2. **Add to Render Environment:**
   ```bash
   HUNTER_IO_API_KEY=your_key_here
   ```
3. **Deploy:** Automatic (no code changes)
4. **Test:** Scrape leads, check if emails are enriched

**Timeline:** 5 minutes  
**Risk:** LOW  
**Cost:** Free (50 requests/mo) or $49/mo (1000 requests)

---

### **PHASE 3: Chrome Setup (ONLY IF NEEDED)**

**⚠️ Only do this if:**
- Apify is too expensive for your volume
- You need full control over scraping logic
- You have budget for Render Standard plan ($25/mo)

1. Create `render-build.sh` (see above)
2. Make it executable: `chmod +x render-build.sh`
3. Update Render build command: `./render-build.sh`
4. Upgrade to Render Standard plan (at minimum)
5. Deploy and test

**Timeline:** 1-2 hours (first time)  
**Risk:** MEDIUM  
**Cost:** $25/mo minimum (Render)

---

## ✅ **FINAL RECOMMENDATIONS:**

### **For Immediate Deployment (RECOMMENDED):**

1. **Use Apify for lead generation** (Layer 1)
2. **Use httpx for website scraping** (Layer 3) - Already works
3. **Use Hunter.io for email enrichment** (Layer 4) - Optional
4. **Skip Selenium** (Layer 2) - Not needed with Apify

**Configuration:**
```bash
# Render Environment Variables
SCRAPING_ENABLED=true
APIFY_API_KEY=your_apify_key
HUNTER_IO_API_KEY=your_hunter_key  # Optional
APIFY_GOOGLE_MAPS_ACTOR_ID=nwua9Gu5YrADL7ZDj

# Build Command
pip install -r requirements.txt

# Start Command  
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

**Result:**
- ✅ Works immediately on Render
- ✅ No Chrome configuration needed
- ✅ Reliable and fast
- ✅ Scales well
- ✅ Professional results

---

## 🎯 **DEPLOYMENT STEPS FOR RENDER:**

### **RIGHT NOW:**

```bash
# 1. Get Apify API key
#    Go to: https://apify.com/sign-up
#    Get your API key from: https://console.apify.com/account/integrations

# 2. Configure Render
#    Dashboard → Backend Service → Environment
#    Add: APIFY_API_KEY=apify_api_xxxxxxxxxxxxx

# 3. Deploy
git push origin main

# 4. Test
#    Create a scraping job from your frontend
#    Check if leads are generated
```

**That's it! No Chrome, no headaches.** 🎉

---

## 📞 **SUPPORT:**

If you encounter issues:

1. **Check Render logs** for specific errors
2. **Verify environment variables** are set correctly
3. **Test Apify key** at https://console.apify.com
4. **Check API quotas** (Apify, Hunter.io)

---

**✅ YOUR WEB CRAWLER IS READY FOR RENDER WITH APIFY!**

**Deployment Time:** 10 minutes  
**Complexity:** LOW  
**Success Rate:** HIGH ⭐⭐⭐⭐⭐

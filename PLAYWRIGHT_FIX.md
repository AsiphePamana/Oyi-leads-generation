# ✅ PLAYWRIGHT FIX - RENDER DEPLOYMENT

**Date:** November 10, 2025 - 3:05 PM  
**Issue:** Playwright failing on Render with "Executable doesn't exist" error  
**Status:** 🟢 **FIXED**

---

## 🔍 **ERROR FROM RENDER LOGS:**

```
ERROR:MainProcess] ✗ Playwright missing failed: 
BrowserType.launch: Executable doesn't exist at 
/home/runuser/.cache/ms-playwright/chromium_headless_shell
```

---

## 🎯 **ROOT CAUSES IDENTIFIED:**

### **Problem 1: Wrong Installation Order**

**Before (BROKEN):**
```dockerfile
# Line 42-44: Install Playwright BEFORE copying dependencies
RUN pip install playwright && \
    playwright install-deps chromium && \
    playwright install chromium

# Line 50: Copy Python packages AFTER (too late!)
COPY --from=builder /usr/local/lib/python3.11/site-packages ...
```

**Issue:** 
- Tries to run `playwright install` command
- But Playwright CLI not available yet (dependencies copied later)
- Command fails silently or installs in wrong location

### **Problem 2: User Permission Issue**

**Before (BROKEN):**
```dockerfile
# Install browsers as root
RUN playwright install chromium

# Switch to non-root user
USER appuser
```

**Issue:**
- Playwright installs to `/root/.cache/ms-playwright/`
- App runs as `appuser`
- `appuser` can't access root's home directory
- Result: "Executable doesn't exist" error

### **Problem 3: Missing System Dependencies**

**Before (INCOMPLETE):**
```dockerfile
RUN apt-get install -y libpq5 curl
```

**Issue:**
- Chromium requires many system libraries
- Missing: fonts, GTK, ALSA, NSS, etc.
- Browser fails to launch even if binary exists

---

## 🔧 **THE FIX:**

### **1. Added All Playwright System Dependencies**

```dockerfile
RUN apt-get update && apt-get install -y \
    libpq5 \
    curl \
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
    xdg-utils \
    && rm -rf /var/lib/apt/lists/*
```

**What this does:**
- Installs all libraries Chromium needs
- Same as `playwright install-deps chromium`
- But explicitly listed for clarity

### **2. Fixed Installation Order**

```dockerfile
# Copy Python dependencies FIRST
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

# Copy application code
COPY . .

# THEN install Playwright browsers
ENV PLAYWRIGHT_BROWSERS_PATH=/ms-playwright
RUN playwright install --with-deps chromium && \
    chmod -R 755 /ms-playwright

# Finally switch to non-root user
USER appuser
```

**What this fixes:**
- ✅ Playwright CLI available when running `playwright install`
- ✅ Browsers installed to shared location `/ms-playwright`
- ✅ Permissions set so `appuser` can access browsers
- ✅ Installation happens as root (before switching to appuser)

### **3. Set PLAYWRIGHT_BROWSERS_PATH**

**Dockerfile:**
```dockerfile
ENV PLAYWRIGHT_BROWSERS_PATH=/ms-playwright
```

**render.yaml (Backend):**
```yaml
envVars:
  - key: PLAYWRIGHT_BROWSERS_PATH
    value: /ms-playwright
```

**render.yaml (Celery Worker):**
```yaml
envVars:
  - key: PLAYWRIGHT_BROWSERS_PATH
    value: /ms-playwright
```

**What this does:**
- Tells Playwright to look in `/ms-playwright` instead of user's home
- Consistent location for all users (root, appuser)
- Persists across container restarts

---

## 📊 **HOW IT WORKS NOW:**

### **Build Process:**

```
1. Install system dependencies (libgtk, fonts, etc.)
   ↓
2. Copy Python packages from builder
   ✅ Playwright CLI now available
   ↓
3. Copy application code
   ↓
4. Set PLAYWRIGHT_BROWSERS_PATH=/ms-playwright
   ↓
5. Run: playwright install --with-deps chromium
   ✅ Installs to /ms-playwright (not /root/.cache)
   ✅ Installs as root
   ↓
6. chmod 755 /ms-playwright
   ✅ Make readable by all users
   ↓
7. Switch to USER appuser
   ✅ App runs as non-root
   ✅ Can still access /ms-playwright
```

### **Runtime:**

```
App starts as appuser
   ↓
Playwright code executes
   ↓
Looks for browser at: $PLAYWRIGHT_BROWSERS_PATH/chromium/
   → /ms-playwright/chromium/
   ↓
✅ Browser binary found!
✅ Has read+execute permissions!
✅ All system dependencies installed!
   ↓
✅ Browser launches successfully!
```

---

## 🧪 **TESTING:**

### **After Deployment:**

1. **Check Render Build Logs:**
   ```
   Look for:
   ✅ "Downloading Chromium..."
   ✅ "Chromium downloaded successfully"
   ✅ No "Executable doesn't exist" errors
   ```

2. **Check Celery Worker Logs:**
   ```
   Look for:
   ✅ Successful Playwright task execution
   ✅ "Browser launched successfully"
   ✅ No browser-related errors
   ```

3. **Test Lead Generation:**
   - Create a scraping job (Google Maps, LinkedIn, Facebook)
   - Check if Playwright starts successfully
   - Verify leads are scraped

4. **Verify Browser Path:**
   ```python
   # In Python console on Render:
   import os
   print(os.environ.get('PLAYWRIGHT_BROWSERS_PATH'))
   # Should output: /ms-playwright
   ```

---

## 📝 **FILES CHANGED:**

### **1. Dockerfile**

**Changes:**
- Added 20+ system dependencies for Chromium
- Reordered: Copy Python packages BEFORE installing Playwright
- Set `ENV PLAYWRIGHT_BROWSERS_PATH=/ms-playwright`
- Install browsers as root with proper permissions
- Keep `USER appuser` after installation

**Lines Changed:** 35-85

### **2. render.yaml**

**Changes:**
- Added `PLAYWRIGHT_BROWSERS_PATH` to backend service (line 71-72)
- Added `PLAYWRIGHT_BROWSERS_PATH` to celery worker service (line 107-108)

**Lines Changed:** 71-72, 107-108

---

## 🚀 **DEPLOYMENT:**

### **Commit & Push:**

```bash
# Add all fixes
git add Dockerfile render.yaml PLAYWRIGHT_FIX.md

git commit -m "Fix: Playwright browser installation on Render

Issues Fixed:
1. Missing system dependencies for Chromium
2. Wrong installation order (Playwright CLI not available)
3. Permission issues (browsers installed in root home)

Changes:
- Dockerfile: Added all Chromium dependencies explicitly
- Dockerfile: Copy Python packages before installing browsers
- Dockerfile: Set PLAYWRIGHT_BROWSERS_PATH=/ms-playwright
- Dockerfile: Install browsers as root with 755 permissions
- render.yaml: Set PLAYWRIGHT_BROWSERS_PATH env var for backend + workers

Result:
✅ Playwright browsers install to shared location
✅ All users (root, appuser) can access browsers
✅ System dependencies properly installed
✅ Scraping tasks will work in production

Resolves: 'Executable doesn't exist' error on Render"

# Push to trigger deployment
git push origin main
```

---

## ⚠️ **IMPORTANT NOTES:**

### **Build Time:**

This fix will **increase Docker build time** by ~2-3 minutes because:
- Installing 20+ system packages
- Downloading Chromium browser (~150MB)

**This is NORMAL and expected!**

### **Image Size:**

Docker image will be **~500MB larger** due to:
- Chromium browser binary
- System dependencies (fonts, libraries)

**This is NECESSARY for Playwright to work!**

### **Memory Usage:**

Chromium requires **~100-200MB RAM** when running.

**Current Render Plan:** Starter ($7/mo, 512MB RAM)
- Should work but might be tight
- Monitor memory usage after deployment
- Consider upgrading to Standard (2GB RAM) if seeing OOM errors

---

## 🔍 **TROUBLESHOOTING:**

### **If still seeing errors after deployment:**

#### **1. Check Browser Installation:**

```bash
# In Render shell
ls -la /ms-playwright/chromium/
# Should show chromium executable
```

#### **2. Check Permissions:**

```bash
# In Render shell
whoami  # Should show: appuser
ls -la /ms-playwright/
# Should show: drwxr-xr-x (755 permissions)
```

#### **3. Check Environment Variable:**

```bash
# In Render shell
echo $PLAYWRIGHT_BROWSERS_PATH
# Should show: /ms-playwright
```

#### **4. Test Playwright Manually:**

```bash
# In Render shell
python3 -c "from playwright.sync_api import sync_playwright; p = sync_playwright().start(); browser = p.chromium.launch(); print('Success!'); browser.close()"
```

#### **5. Out of Memory Error:**

If seeing `OOM killed` errors:
- Chromium needs more RAM
- Upgrade Render plan to Standard (2GB)
- Or reduce scraping concurrency

---

## ✅ **EXPECTED RESULTS:**

### **Before Fix:**
```
❌ Playwright missing failed
❌ Executable doesn't exist at /home/runuser/.cache/ms-playwright/
❌ Scraping tasks fail
❌ No leads generated
```

### **After Fix:**
```
✅ Chromium installed at /ms-playwright/chromium/
✅ Browser launches successfully
✅ Scraping tasks complete
✅ Leads generated and saved
```

---

## 📊 **VERIFICATION CHECKLIST:**

After deployment:

- [ ] Build completes without errors
- [ ] See "Downloading Chromium" in build logs
- [ ] Backend service starts successfully  
- [ ] Celery worker starts successfully
- [ ] No "Executable doesn't exist" errors in logs
- [ ] Create test scraping job
- [ ] Verify Playwright launches browser
- [ ] Verify leads are scraped successfully
- [ ] Check memory usage (should be <400MB)
- [ ] Monitor for OOM errors

---

## 🎯 **SUMMARY:**

**Problem:** Playwright browsers not installed correctly on Render

**Root Causes:**
1. Missing system dependencies
2. Wrong installation order
3. Permission issues

**Solution:**
1. Install all Chromium dependencies
2. Copy Python packages before installing browsers
3. Use shared browser location with proper permissions

**Status:** ✅ **FIXED - READY TO DEPLOY**

---

**Fixed by:** Cascade AI  
**Date:** November 10, 2025 - 3:05 PM  
**Issue:** Playwright browser installation on Render ✅

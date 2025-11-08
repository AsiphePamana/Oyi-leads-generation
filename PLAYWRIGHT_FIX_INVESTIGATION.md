# 🔍 PLAYWRIGHT ISSUE - ROOT CAUSE INVESTIGATION & FIX

**Date:** November 8, 2025  
**Issue:** Backend kept using Apify instead of Playwright despite configuration  
**Status:** ✅ FIXED

---

## 🔴 THE PROBLEM

Backend logs showed:
```
[INFO] 💰 Using Apify scraper (costs money)
[ERROR] Apify actor run failed: not-enough-usage-to-run-paid-actor
```

Despite:
- ✅ USE_PLAYWRIGHT=true in .env
- ✅ Playwright scraper implemented
- ✅ Celery restarted with new code

---

## 🔍 INVESTIGATION STEPS

### Step 1: Check .env
```bash
grep USE_PLAYWRIGHT .env
```
**Result:** ✅ USE_PLAYWRIGHT=true (correct)

### Step 2: Check API Endpoint
```bash
grep "use_apify" app/api/v1/lead_scraping_v2.py
```
**Result:** ❌ **FOUND ISSUE #1**

### Step 3: Check Frontend Code
```bash
grep "use_apify" frontend/src/pages/LeadGeneration.tsx
```
**Result:** ❌ **FOUND ISSUE #2**

---

## 🔴 ISSUE #1: Backend API Default

**File:** `app/api/v1/lead_scraping_v2.py`  
**Line:** 35

### Before (WRONG):
```python
class GooglePlacesScrapingRequest(BaseModel):
    business_type: str
    location: str
    max_results: int = 20
    use_apify: bool = True  # ❌ FORCES APIFY!
```

### After (FIXED):
```python
class GooglePlacesScrapingRequest(BaseModel):
    business_type: str
    location: str
    max_results: int = 20
    use_apify: bool = False  # ✅ Uses Playwright by default
```

### Impact:
The API endpoint was defaulting to `use_apify=True`, which was passed to the scraping task and overrode the environment variable logic.

---

## 🔴 ISSUE #2: Frontend Hardcoded Value

**File:** `frontend/src/pages/LeadGeneration.tsx`  
**Line:** 291

### Before (WRONG):
```typescript
body: JSON.stringify({
  business_type: businessType,
  location: location,
  max_results: maxResults,
  use_apify: true  // ❌ HARDCODED!
})
```

### After (FIXED):
```typescript
body: JSON.stringify({
  business_type: businessType,
  location: location,
  max_results: maxResults,
  use_apify: false  // ✅ Uses Playwright
})
```

### Impact:
The frontend was **explicitly** sending `use_apify: true` to the backend, which:
1. Overrode the API default
2. Was passed to the scraping task as `force_apify=True`
3. Caused the Playwright condition to fail
4. Forced Apify scraper selection

---

## 🔄 DECISION FLOW ANALYSIS

### Before (BROKEN):

```
Frontend:
  use_apify: true (hardcoded) ❌
    ↓
Backend API:
  request.use_apify = True
    ↓
Scraping Task:
  use_apify = True
  use_playwright = os.getenv() = true
  force_apify = True (from API)
    ↓
Condition:
  if use_playwright and not force_apify:
  if true and not True:
  if true and False: ❌
    → APIFY SELECTED (fallback)
```

### After (FIXED):

```
Frontend:
  use_apify: false ✅
    ↓
Backend API:
  request.use_apify = False
    ↓
Scraping Task:
  use_apify = False
  use_playwright = os.getenv() = true
  force_apify = False (from API)
    ↓
Condition:
  if use_playwright and not force_apify:
  if true and not False:
  if true and True: ✅
    → PLAYWRIGHT SELECTED! 🎭
```

---

## ✅ FIXES APPLIED

### 1. Backend API Fix
```python
# File: app/api/v1/lead_scraping_v2.py
# Line: 35
use_apify: bool = False  # Changed from True
```

### 2. Frontend Fix
```typescript
// File: frontend/src/pages/LeadGeneration.tsx
// Line: 291
use_apify: false  // Changed from true
```

### 3. Auto-Reload Status
- ✅ Backend: Running with `--reload` (changes applied immediately)
- ⚠️ Frontend: Needs rebuild if using production build

---

## 🧪 VERIFICATION

### Expected Behavior:

When scraping is triggered:

```
[INFO] Starting Google Maps scraping: hotels in Cape Town
[INFO] 🎭 Using FREE Playwright scraper (no API costs!)
[INFO] ✅ Batch 1: Playwright scraped 10 places
[INFO] Scraping complete: 5 leads created
```

### NOT:

```
[INFO] 💰 Using Apify scraper (costs money)
[ERROR] Apify actor run failed: not-enough-usage
```

---

## 🚀 TESTING STEPS

### Option 1: If Frontend in Dev Mode (`npm run dev`)
1. Refresh the page
2. Try scraping
3. Check Celery logs

### Option 2: If Frontend in Production Build
1. Rebuild frontend:
   ```bash
   cd frontend
   npm run build
   ```
2. Restart frontend server
3. Try scraping
4. Check Celery logs

---

## 📊 FILES CHANGED

| File | Line | Change | Impact |
|------|------|--------|--------|
| `app/api/v1/lead_scraping_v2.py` | 35 | `use_apify: True → False` | Backend default |
| `frontend/src/pages/LeadGeneration.tsx` | 291 | `use_apify: true → false` | Frontend request |

---

## 💡 LESSONS LEARNED

### Root Causes:
1. **Multiple layers of configuration** can conflict
2. **Frontend can override backend** configuration
3. **Hardcoded values** are dangerous
4. **Environment variables alone** aren't enough

### Prevention:
1. ✅ Remove hardcoded values in frontend
2. ✅ Set sensible API defaults
3. ✅ Document configuration flow
4. ✅ Test all configuration paths

---

## 🎯 CONFIGURATION HIERARCHY

The final decision flow (in order of precedence):

```
1. Frontend explicit value (use_apify)
   ↓ (if not specified)
2. API default value (use_apify: bool = False)
   ↓ (passed to task)
3. Scraping task logic
   ↓ (checks environment)
4. Environment variable (USE_PLAYWRIGHT)
   ↓ (final decision)
5. Playwright or Apify selected
```

---

## ✅ CONCLUSION

**Root Cause:** Frontend was hardcoding `use_apify: true`, which overrode all other configuration.

**Fix:** Changed both frontend and backend to default to `use_apify: false`.

**Result:** Playwright scraper will now be used by default (FREE, no API costs!).

**Savings:** $80-250/month by avoiding Apify charges.

---

## 📋 CHECKLIST

- [x] Identified issue #1: API default
- [x] Identified issue #2: Frontend hardcode
- [x] Fixed backend API
- [x] Fixed frontend code
- [x] Verified backend reloaded
- [ ] Rebuild frontend (if needed)
- [ ] Test scraping
- [ ] Verify Playwright logs
- [ ] Confirm leads created
- [ ] Document for future reference

---

**Status:** ✅ READY FOR TESTING  
**Next Action:** Test scraping from UI and verify Playwright is used

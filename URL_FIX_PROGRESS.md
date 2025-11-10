# 🔧 HARDCODED URL FIX - PROGRESS REPORT

**Date:** November 10, 2025 - 1:10 PM  
**Status:** 🟡 **IN PROGRESS - 50% COMPLETE**

---

## ✅ **FIXED FILES:**

### **1. render.yaml** ✅
- Fixed `VITE_API_URL` configuration
- Now using `dockerBuildArgs` instead of `envVars`
- Removed `/api/v1` suffix (added by normalizeUrl)
- Added `migrations/**` to buildFilter

### **2. TeamInvite.tsx** ✅
- Added `import { API_URL } from '../lib/api'`
- Replaced all hardcoded URLs with `API_URL`
- All 2 instances fixed

### **3. Organizations.tsx** ✅
- Added `import { API_URL } from '../lib/api'`
- Replaced all hardcoded URLs with `API_URL`
- All 3 instances fixed

### **4. Settings.tsx** ⚠️ PARTIALLY FIXED
- Import already added
- 1 instance fixed manually
- **4 instances remain** (lines 84, 166, 219, 248, 289)

---

## ❌ **REMAINING FILES TO FIX:**

### **5. LeadGeneration.tsx** ❌ CRITICAL
**Instances:** 7+ hardcoded URLs
**Priority:** HIGH - Main feature page

**Locations:**
- Line ~95: fetchOrganization
- Line ~117: fetchPlatforms  
- Line ~141: fetchQuota
- Line ~175: WebSocket URL construction
- Line ~308: Polling fallback
- Line ~400: fetchRecentLeads
- Line ~447: Lead generation submit
- Line ~580: Save leads

**Special Notes:**
- WebSocket URL needs special handling
- Uses both API_URL and API_BASE_URL

---

### **6. Leads.tsx** ❌ CRITICAL
**Instances:** Multiple hardcoded URLs
**Priority:** HIGH - Core functionality

**Locations:**
- Line ~162: Export functionality
- Other fetch calls throughout

**Special Notes:**
- Export URL construction needs API_BASE_URL

---

### **7. PackageManagement.tsx** ❌ IMPORTANT
**Instances:** 5 hardcoded URLs
**Priority:** MEDIUM - Admin feature

**Locations:**
- Line ~92: fetchPackages
- Line ~124: createPackage
- Line ~181: deletePackage  
- Line ~206: updatePackage archive status
- Line ~239: updatePackage edit

---

### **8. Campaigns.tsx** ❌ IMPORTANT
**Instances:** Multiple hardcoded URLs
**Priority:** MEDIUM - Email campaigns

**Needs investigation** - haven't checked yet

---

## 📊 **PROGRESS:**

```
Total Files: 8
✅ Fixed: 3 (TeamInvite, Organizations, render.yaml)
⚠️  Partial: 1 (Settings)
❌ Remaining: 4 (LeadGeneration, Leads, PackageManagement, Campaigns)

Progress: 50% Complete
```

---

## 🎯 **RECOMMENDED APPROACH:**

### **Option 1: Manual Fix (Safest)** ✅ RECOMMENDED
Fix each file individually with multi_edit to ensure accuracy

**Advantages:**
- Precise control
- Can handle special cases (WebSocket URLs)
- Easy to review changes

**Time:** ~15-20 minutes

### **Option 2: Batch Script** ⚠️ RISKY
Use sed script to replace all at once

**Disadvantages:**
- May break WebSocket URL logic
- Hard to review changes
- Risk of over-replacement

---

## ⚡ **IMMEDIATE ACTIONS NEEDED:**

### **1. Fix Settings.tsx (Quick)**
Replace remaining 4 instances:

```typescript
// Find and replace all remaining:
const apiBaseUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000';
// With: (nothing, just delete the line)

// And replace:
${apiBaseUrl}/api/v1/
// With:
${API_URL}/
```

### **2. Fix LeadGeneration.tsx (Critical)**
This is the MOST IMPORTANT file - handles lead scraping

**WebSocket special case:**
```typescript
// BEFORE:
const apiBaseUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000';
const wsProtocol = apiBaseUrl.startsWith('https') ? 'wss' : 'ws';
const wsHost = apiBaseUrl.replace(/^https?:\/\//, '');
const wsUrl = `${wsProtocol}://${wsHost}/api/v1/scraping/ws/${taskId}`;

// AFTER:
import { API_BASE_URL } from '../lib/api';
const wsProtocol = API_BASE_URL.startsWith('https') ? 'wss' : 'ws';
const wsHost = API_BASE_URL.replace(/^https?:\/\//, '');
const wsUrl = `${wsProtocol}://${wsHost}/api/v1/scraping/ws/${taskId}`;
```

### **3. Fix Leads.tsx (Critical)**
Export functionality needs special attention

### **4. Fix PackageManagement.tsx (Important)**
Admin feature - 5 instances

### **5. Fix Campaigns.tsx (Important)**
Email campaigns feature

---

## 🧪 **TESTING PLAN:**

After all fixes:

1. **Build Test:**
   ```bash
   cd frontend
   npm run build
   ```
   Should complete without errors

2. **Search for Localhost:**
   ```bash
   grep -r "localhost:8000" frontend/dist/
   ```
   Should return NO results

3. **Functional Test (Local):**
   - Test each fixed page
   - Verify API calls work
   - Check browser console for errors

4. **Deploy to Render:**
   - Push to GitHub
   - Wait for deployment
   - Test in production

---

## 📝 **COMMIT STRATEGY:**

### **Option A: Single Commit (After all fixes)**
```bash
git add .
git commit -m "Fix: Replace all hardcoded localhost URLs with API_URL config

- Fixed render.yaml: Use dockerBuildArgs for VITE variables
- Fixed TeamInvite.tsx: Use API_URL from lib/api
- Fixed Organizations.tsx: Use API_URL from lib/api
- Fixed Settings.tsx: Use API_URL from lib/api
- Fixed LeadGeneration.tsx: Use API_URL/API_BASE_URL
- Fixed Leads.tsx: Use API_URL for all endpoints
- Fixed PackageManagement.tsx: Use API_URL
- Fixed Campaigns.tsx: Use API_URL
- All production URLs now use centralized config
- Fixes CORS and connection errors in production"
```

### **Option B: Incremental Commits (Current approach)**
Commit after fixing each critical file

---

## ⚠️ **CRITICAL WARNING:**

**DO NOT deploy to production until ALL files are fixed!**

Current state:
- ✅ Backend: Works fine
- ⚠️  Frontend: Partially broken
  - ✅ Team Invites: Works
  - ✅ Organizations: Works
  - ❌ Lead Generation: BROKEN (localhost calls)
  - ❌ Leads: BROKEN (localhost calls)
  - ❌ Campaigns: BROKEN (localhost calls)
  - ❌ Packages: BROKEN (localhost calls)

---

## 🚀 **NEXT STEPS:**

1. ✅ Fix Settings.tsx (5 min)
2. ⚠️  Fix LeadGeneration.tsx (10 min) - MOST CRITICAL
3. ⚠️  Fix Leads.tsx (5 min) - CRITICAL
4. Fix PackageManagement.tsx (5 min)
5. Fix Campaigns.tsx (5 min)
6. Test build
7. Commit and push
8. Deploy to Render
9. Test in production

**Estimated time to complete:** 30 minutes

---

**Continue fixing now...**

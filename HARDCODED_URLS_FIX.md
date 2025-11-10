# 🔧 HARDCODED URLs FIX - Production Issue

**Date:** November 10, 2025 - 1:05 PM  
**Status:** ⚠️ **CRITICAL - MULTIPLE FILES AFFECTED**

---

## 🎯 **ISSUE FOUND:**

**6 pages** have hardcoded localhost fallback URLs that will cause production issues!

### **Affected Files:**
1. ✅ `Settings.tsx` - PARTIALLY FIXED (some remain)
2. ❌ `Campaigns.tsx`
3. ❌ `LeadGeneration.tsx`
4. ❌ `Leads.tsx`
5. ❌ `Organizations.tsx`
6. ❌ `PackageManagement.tsx`

---

## 🐛 **THE PROBLEM:**

### **Current Pattern (BAD):**
```typescript
const apiBaseUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000';
const response = await fetch(`${apiBaseUrl}/api/v1/endpoint`, {...});
```

### **Why This is Dangerous:**
1. ❌ If `VITE_API_URL` not set during build → falls back to localhost
2. ❌ Production users will try to call `http://localhost:8000` 
3. ❌ CORS errors in production
4. ❌ "Connection refused" errors
5. ❌ App appears broken to users

---

## ✅ **THE SOLUTION:**

### **Use Centralized API Config:**
```typescript
// Import from lib/api.ts
import { API_URL } from '../lib/api';

// Use directly (already handles /api/v1)
const response = await fetch(`${API_URL}/endpoint`, {...});
```

### **Benefits:**
- ✅ Single source of truth
- ✅ Proper fallback handling
- ✅ Automatic /api/v1 suffix
- ✅ Works in dev and production
- ✅ Easier to maintain

---

## 📋 **FILES TO FIX:**

### **1. Settings.tsx**
**Occurrences:** 5 instances
**Status:** Need to replace remaining instances with `API_URL`

### **2. Campaigns.tsx**
**Occurrences:** Multiple
**Needs:** Import `API_URL` and replace all `apiBaseUrl` uses

### **3. LeadGeneration.tsx** 
**Occurrences:** 7 instances
**Needs:** Import `API_URL` and replace all `apiBaseUrl` uses
**Special:** Also has WebSocket URL construction

### **4. Leads.tsx**
**Occurrences:** Multiple (including export functionality)
**Needs:** Import `API_URL` and replace all `apiBaseUrl` uses

### **5. Organizations.tsx**
**Occurrences:** 3 instances
**Needs:** Import `API_URL` and replace all `apiBaseUrl` uses

### **6. PackageManagement.tsx**
**Occurrences:** 5 instances
**Needs:** Import `API_URL` and replace all `apiBaseUrl` uses

---

## 🔍 **API_URL CONFIGURATION:**

From `lib/api.ts`:
```typescript
const ENV_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';

const normalizeUrl = (url: string) => {
  const clean = url.replace(/\/$/, '');
  return clean.endsWith('/api/v1') ? clean : `${clean}/api/v1`;
};

export const API_URL = normalizeUrl(ENV_URL);
export const API_BASE_URL = API_URL.replace(/\/api\/v1$/, '');
```

**Key Points:**
- `API_URL` already includes `/api/v1`
- `API_BASE_URL` is without `/api/v1` (for special cases)
- Normalization handles trailing slashes
- Fallback is localhost (for development only)

---

## ⚡ **QUICK FIX PATTERN:**

### **Before:**
```typescript
const apiBaseUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000';
const response = await fetch(`${apiBaseUrl}/api/v1/leads`, {...});
```

### **After:**
```typescript
import { API_URL } from '../lib/api';
const response = await fetch(`${API_URL}/leads`, {...});
```

**Note:** Remove `/api/v1` from endpoint since `API_URL` already includes it!

---

## 🚀 **IMPLEMENTATION PLAN:**

### **Step 1: Settings.tsx**
- Replace remaining 4 instances with `API_URL`
- Remove duplicate imports

### **Step 2: Organizations.tsx**
- Add `import { API_URL } from '../lib/api'`
- Replace all 3 `apiBaseUrl` instances
- Remove `/api/v1` from endpoints

### **Step 3: LeadGeneration.tsx**
- Add `import { API_URL, API_BASE_URL } from '../lib/api'`
- Replace all 7 `apiBaseUrl` instances
- Fix WebSocket URL to use `API_BASE_URL`

### **Step 4: PackageManagement.tsx**
- Add `import { API_URL } from '../lib/api'`
- Replace all 5 `apiBaseUrl` instances

### **Step 5: Leads.tsx**
- Add `import { API_URL, API_BASE_URL } from '../lib/api'`
- Replace instances
- Fix export URL construction

### **Step 6: Campaigns.tsx**
- Add `import { API_URL } from '../lib/api'`
- Replace all instances

---

## 🧪 **TESTING CHECKLIST:**

After fixes:
- [ ] Build frontend locally: `npm run build`
- [ ] Check build output for localhost references
- [ ] Test in development (should still work)
- [ ] Deploy to Render
- [ ] Test all affected pages in production
- [ ] Verify no CORS errors in console
- [ ] Test each API call works correctly

---

## ⚠️ **CRITICAL FOR PRODUCTION:**

**This must be fixed before production launch!**

Without this fix:
- ❌ App will appear broken to users
- ❌ "Connection refused" errors everywhere
- ❌ No data will load
- ❌ Complete application failure

---

**Fixing now...**

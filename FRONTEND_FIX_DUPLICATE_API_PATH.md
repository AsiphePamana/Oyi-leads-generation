# 🔧 Frontend Fix - Duplicate /api/v1 in URL

**Issue:** Email verification fails with 404 error  
**Root Cause:** URL has `/api/v1` twice: `/api/v1/api/v1/users/verify-email`  
**Location:** Frontend configuration

---

## 🎯 The Problem

**Current URL being called:**
```
https://oyi-backend-v2r6.onrender.com/api/v1/api/v1/users/verify-email
                                      ^^^^^^^^ ^^^^^^^^
                                      DUPLICATE!
```

**Correct URL should be:**
```
https://oyi-backend-v2r6.onrender.com/api/v1/users/verify-email
```

---

## 📍 Files to Fix

### File: `frontend/src/pages/VerifyEmail.tsx`

**Line 6:**
```typescript
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';
```

**Line 27:**
```typescript
const response = await axios.post(`${API_BASE_URL}/api/v1/users/verify-email`, { token });
```

---

## ✅ Solution

You have **TWO options** to fix this:

### Option 1: Fix the Environment Variable (RECOMMENDED)

**In Render Dashboard for Frontend:**

1. Go to your frontend service on Render
2. Navigate to "Environment" tab
3. Find or add `VITE_API_URL`
4. **Change from:**
   ```
   VITE_API_URL=https://oyi-backend-v2r6.onrender.com/api/v1
   ```
   **To:**
   ```
   VITE_API_URL=https://oyi-backend-v2r6.onrender.com
   ```
5. Save and redeploy

**For local development (.env file):**
```bash
# Change from:
VITE_API_URL=http://localhost:8000/api/v1

# To:
VITE_API_URL=http://localhost:8000
```

---

### Option 2: Fix the Code

**In `frontend/src/pages/VerifyEmail.tsx` line 27:**

**Change from:**
```typescript
const response = await axios.post(`${API_BASE_URL}/api/v1/users/verify-email`, { token });
```

**To:**
```typescript
const response = await axios.post(`${API_BASE_URL}/users/verify-email`, { token });
```

---

## 🔍 Why This Happened

The `VITE_API_URL` environment variable is set to:
```
https://oyi-backend-v2r6.onrender.com/api/v1
```

Then the code adds `/api/v1/users/verify-email` to it, resulting in:
```
https://oyi-backend-v2r6.onrender.com/api/v1 + /api/v1/users/verify-email
                                      ^^^^^^^^   ^^^^^^^^
                                      BASE URL   CODE ADDS THIS
```

---

## 🧪 How to Test

### 1. After Fixing, Test Locally

```bash
cd frontend
npm run dev
```

Register a new user and check the network tab in browser dev tools.

**Look for:**
```
POST https://oyi-backend-v2r6.onrender.com/api/v1/users/verify-email
```

**NOT:**
```
POST https://oyi-backend-v2r6.onrender.com/api/v1/api/v1/users/verify-email
```

### 2. Check Other API Calls

This issue might affect other API endpoints too. Search for similar patterns:

```bash
cd frontend/src
grep -r "/api/v1/" .
```

Check if other files also have the duplicate path issue.

---

## 📋 Complete Fix Checklist

- [ ] **Option 1 (Recommended):** Update `VITE_API_URL` in Render to remove `/api/v1`
- [ ] **OR Option 2:** Update code in `VerifyEmail.tsx` to remove `/api/v1/`
- [ ] Redeploy frontend on Render
- [ ] Test with new user registration
- [ ] Verify email link works
- [ ] Check other API endpoints aren't affected

---

## 🔎 Other Files That Might Need Checking

The same issue might exist in other files. Check these:

```bash
cd frontend/src

# Search for API calls
grep -r "api/v1" . --include="*.tsx" --include="*.ts"
```

**Common files to check:**
- `src/lib/api.ts` - Main API client
- `src/pages/Login.tsx` - Login endpoint
- `src/pages/Register.tsx` - Registration endpoint
- `src/contexts/AuthContext.tsx` - Auth API calls
- Any other files making API calls

---

## 💡 Best Practice

**Recommended API Configuration:**

### In `.env` or Render Environment:
```bash
VITE_API_URL=https://oyi-backend-v2r6.onrender.com
```

### In Code:
```typescript
// Good ✅
axios.post(`${API_BASE_URL}/api/v1/users/verify-email`, data)

// Bad ❌
axios.post(`${API_BASE_URL}/users/verify-email`, data)  // Missing /api/v1
```

This way:
- Base URL doesn't include `/api/v1`
- Code explicitly adds `/api/v1` to each endpoint
- Clear separation of concerns
- Easy to change API version if needed

---

## 🚀 Quick Fix Command

If you want to fix all occurrences at once:

```bash
cd frontend/src

# Find all files with the duplicate pattern
grep -r "API_BASE_URL}/api/v1/" . --include="*.tsx" --include="*.ts"

# This will show you all files that need fixing
```

---

## ✅ Expected Result

After fixing, when a user clicks the verification link:

1. Frontend calls: `https://oyi-backend-v2r6.onrender.com/api/v1/users/verify-email`
2. Backend receives request successfully (200 OK)
3. User email gets verified
4. User can log in

---

**Status:** Ready to fix  
**Priority:** HIGH  
**Estimated Fix Time:** 5 minutes  
**Requires:** Frontend redeploy

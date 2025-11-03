# 🧪 Email Verification Testing Checklist

## Test Started: November 4, 2025

---

## ✅ Pre-Test Verification

- [x] Frontend running on http://localhost:3000
- [x] Fix applied to VerifyEmail.tsx
- [ ] Backend running (check if needed)

---

## 📋 Test Steps

### 1. Register New User

**Action:** Register a new test user

**Details:**
- Email: ___________________________
- Name: Test User
- Company: Test Company

**Expected Backend Logs:**
```
🎫 CREATING VERIFICATION TOKEN
📝 Generated token: <uuid>
✅ Token saved to database
   Token ID: <number>
   User Email: <your-email>
   Token: <full-token>
📧 Verification URL that will be sent:
   https://oyi-frontend-v2r6.onrender.com/verify-email?token=<token>
✅ Verification email sent successfully
```

**Result:** ☐ Success ☐ Failed

**Notes:**
_________________________________________________
_________________________________________________

---

### 2. Check Email

**Action:** Check your email inbox (and spam folder)

**Expected:**
- Email from "OYI Drive"
- Subject: "Verify Your Email Address - OYI Drive"
- Contains verification link

**Verification Link Format:**
```
https://oyi-frontend-v2r6.onrender.com/verify-email?token=<uuid>
```

**Result:** ☐ Email received ☐ Not received

**Notes:**
_________________________________________________
_________________________________________________

---

### 3. Click Verification Link

**Action:** Click the verification link in the email

**Expected Frontend Behavior:**
1. Shows "Verifying Email" with spinner
2. Makes POST request to backend
3. Shows "Verification Successful!" message
4. Redirects to dashboard after 2 seconds

**Expected URL Called (Check Browser Dev Tools - Network Tab):**
```
POST http://localhost:8000/api/v1/users/verify-email
```

**NOT:**
```
POST http://localhost:8000/api/v1/api/v1/users/verify-email  ❌
```

**Expected Backend Logs:**
```
🔍 EMAIL VERIFICATION ATTEMPT
📧 Token received: <token>
📧 Token length: 36
📊 Total EMAIL_VERIFICATION tokens in database: X
📊 Unused EMAIL_VERIFICATION tokens: X
🔎 Searching for token in database...
✅ Token found in database!
   Token ID: <number>
   User ID: <number>
👤 User found: <email>
   Current verification status: False
🔄 Setting is_email_verified=True...
🔄 Marking token as used...
💾 Committing to database...
✅ After commit - User verification status: True
🎉 Email verification successful
```

**Result:** ☐ Success ☐ Failed

**Error Message (if failed):**
_________________________________________________
_________________________________________________

---

### 4. Verify Database State

**Action:** Run diagnostics to confirm

```bash
cd /home/asiphepamana/Documents/Development/Oyi\ Lead\ Generation/Oyi-backend/Oyi-leads-generation
source venv/bin/activate
python diagnose_verification_tokens.py
```

**Check:**
- [ ] Token marked as used
- [ ] User email_verified = True
- [ ] Token used_at timestamp set

**Result:** ☐ Verified ☐ Not verified

---

### 5. Test Login

**Action:** Try to log in with the verified user

**Expected:**
- Login succeeds
- Redirected to dashboard
- No "Please verify your email" error

**Result:** ☐ Login successful ☐ Login failed

**Notes:**
_________________________________________________
_________________________________________________

---

## 🎯 Test Results Summary

### Overall Status: ☐ PASS ☐ FAIL

### Issues Found:
_________________________________________________
_________________________________________________
_________________________________________________

### Screenshots/Logs:
_________________________________________________
_________________________________________________
_________________________________________________

---

## 🔍 Debugging (If Test Fails)

### Check Browser Console
```javascript
// Open browser dev tools (F12)
// Go to Console tab
// Look for errors or API calls
```

### Check Network Tab
```
1. Open dev tools (F12)
2. Go to Network tab
3. Click verification link
4. Look for the POST request
5. Check the URL - should be /api/v1/users/verify-email (not duplicate)
6. Check response status - should be 200 OK
```

### Check Backend Logs
```bash
# If running locally
tail -f logs/app.log

# If on Render
# Go to Render Dashboard → Logs
```

### Run Diagnostics
```bash
source venv/bin/activate
python diagnose_verification_tokens.py
```

---

## ✅ Success Criteria

All of these must be true:

- [x] Fix applied to VerifyEmail.tsx
- [ ] User can register
- [ ] Verification email received
- [ ] Verification link has correct format
- [ ] Clicking link calls correct URL (no duplicate /api/v1)
- [ ] Backend returns 200 OK
- [ ] User email_verified set to True in database
- [ ] Token marked as used
- [ ] User can log in successfully

---

**Test Completed:** _______________
**Tester:** _______________
**Result:** ☐ PASS ☐ FAIL

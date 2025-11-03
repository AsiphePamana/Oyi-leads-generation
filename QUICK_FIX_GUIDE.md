# 🚀 Quick Fix Guide - Email Verification Issue

## 🎯 The Problem
Users see "Verification Failed - Verification link is invalid. Not Found" because `FRONTEND_URL` is set to a local network IP address instead of the production URL.

---

## ✅ The Solution (5 Minutes)

### Step 1: Update FRONTEND_URL in Render

1. Go to [Render Dashboard](https://dashboard.render.com/)
2. Select your backend service: **oyi-backend-v2r6**
3. Click **Environment** tab
4. Find or add `FRONTEND_URL` variable
5. Set value to: `https://oyi-frontend-v2r6.onrender.com`
6. Click **Save Changes**
7. Wait for automatic redeploy (~2-3 minutes)

### Step 2: Verify the Fix

```bash
# Activate virtual environment
source venv/bin/activate

# Check configuration
python check_frontend_url_config.py
```

**Expected output:**
```
✅ CORRECT: FRONTEND_URL points to production Render deployment
```

### Step 3: Test Registration

1. Register a new test user
2. Check email for verification link
3. Link should be: `https://oyi-frontend-v2r6.onrender.com/verify-email?token=xxx`
4. Click link → Should verify successfully
5. Try logging in → Should work!

---

## 🔧 For Existing Unverified Users

### Option 1: Resend Verification Emails (Recommended)

```bash
source venv/bin/activate
python resend_verification_emails.py
```

**Interactive menu:**
- Option 1: List unverified users
- Option 2: Resend to specific user
- Option 3: Resend to all unverified users

**Or resend to specific user:**
```bash
python resend_verification_emails.py user@example.com
```

### Option 2: Manual Database Update (Quick but less ideal)

```bash
# Connect to your database
psql $DATABASE_URL

# Verify specific users
UPDATE users 
SET is_email_verified = true 
WHERE email = 'user@example.com';

# Or verify all unverified users (use with caution!)
UPDATE users 
SET is_email_verified = true 
WHERE is_email_verified = false;
```

---

## 🧪 Diagnostic Tools

### Check FRONTEND_URL Configuration
```bash
python check_frontend_url_config.py
```

### Run Full Diagnostics
```bash
python diagnose_verification_tokens.py
```

### Test Specific Token
```bash
python diagnose_verification_tokens.py <token-string>
```

---

## 📋 Checklist

- [ ] Updated `FRONTEND_URL` in Render environment variables
- [ ] Waited for Render to redeploy
- [ ] Ran `check_frontend_url_config.py` - shows production URL
- [ ] Tested new user registration
- [ ] Verified email link works
- [ ] Tested login after verification
- [ ] Resent emails to existing unverified users (optional)

---

## 🎓 What Was Fixed

### Before
```
FRONTEND_URL=http://192.168.0.145:3000
Verification link: http://192.168.0.145:3000/verify-email?token=xxx
Result: ❌ Not Found (only works on local network)
```

### After
```
FRONTEND_URL=https://oyi-frontend-v2r6.onrender.com
Verification link: https://oyi-frontend-v2r6.onrender.com/verify-email?token=xxx
Result: ✅ Works for everyone
```

---

## 📊 Enhanced Logging

We've added detailed logging to help debug issues. Check Render logs for:

### During Registration
```
🎫 CREATING VERIFICATION TOKEN
📝 Generated token: xxx
✅ Token saved to database
📧 Verification URL that will be sent: https://...
✅ Verification email sent successfully
```

### During Verification
```
🔍 EMAIL VERIFICATION ATTEMPT
📧 Token received: xxx
📊 Total EMAIL_VERIFICATION tokens in database: X
🔎 Searching for token in database...
✅ Token found in database!
👤 User found: user@example.com
🎉 Email verification successful
```

---

## 🆘 If Issues Persist

1. **Check Render Logs**
   - Go to Render Dashboard → oyi-backend-v2r6 → Logs
   - Look for error messages during verification

2. **Run Diagnostics**
   ```bash
   python diagnose_verification_tokens.py
   ```

3. **Check Database**
   - Verify tokens are being created
   - Check token expiration times
   - Verify user email addresses

4. **Test Email Delivery**
   - Check spam folder
   - Verify SMTP credentials
   - Check email service logs

---

## 📞 Need Help?

If you're still experiencing issues:

1. Run full diagnostics and save output
2. Check Render logs for errors
3. Verify FRONTEND_URL is correct
4. Test with a fresh user registration

---

**Last Updated:** November 3, 2025  
**Status:** Ready to Deploy  
**Estimated Fix Time:** 5 minutes

# 🔍 Updated Diagnosis - Verification Issue

**Date:** November 3, 2025  
**Status:** FRONTEND_URL is correct, investigating other causes

---

## ✅ Confirmed Working

- FRONTEND_URL is correctly set to `https://oyi-frontend-v2r6.onrender.com` in Render
- Configuration is correct

---

## 🐛 Possible Root Causes

Since FRONTEND_URL is correct, the issue must be one of these:

### 1. **Tokens Not Being Saved to Database**

**Symptoms:**
- Users register successfully
- No verification email received
- Token not found when trying to verify

**Possible Causes:**
- Database transaction rolling back
- Exception during token creation
- Database connection issue

**How to Check:**
```bash
# Run on Render or locally
python diagnose_verification_tokens.py
```

Look for:
- Are new tokens being created?
- Check "Recent Email Verification Tokens" section
- If no recent tokens → database save is failing

---

### 2. **Emails Not Being Sent**

**Symptoms:**
- User registers successfully
- Token saved to database
- No email received (check spam too!)

**Possible Causes:**
- SMTP authentication failure
- SMTP credentials incorrect
- Email service timeout
- Network/firewall blocking SMTP

**How to Check Render Logs:**
```
Look for:
✅ Token saved to database
❌ Failed to send verification email

OR

SMTPAuthenticationError
Connection timeout
```

**Test SMTP:**
```bash
source venv/bin/activate
python test_smtp_connection.py
```

---

### 3. **Exception During Registration**

**Symptoms:**
- Registration appears to succeed
- But nothing is saved
- Silent failure

**Possible Causes:**
- Exception thrown after token creation
- Transaction rolled back in exception handler
- Email sending throws exception → triggers rollback

**How to Check Render Logs:**
```
Look for:
"Registration error: <error message>"
"Rollback the transaction"
```

---

### 4. **Email Sending Exception Causes Rollback**

**CRITICAL ISSUE FOUND:**

In `app/api/v1/auth.py`, the flow is:
1. Create user → commit
2. Create organization → commit  
3. Create token → commit
4. Send email (if this throws exception...)
5. Exception handler catches it
6. Rolls back transaction
7. Token is deleted from database!

**The Problem:**
If email sending throws an exception (not just returns False), the entire registration gets rolled back.

---

## 🧪 Diagnostic Steps

### Step 1: Check Render Logs

1. Go to Render Dashboard → oyi-backend-v2r6 → Logs
2. Register a new test user
3. Look for these patterns:

**Pattern A: Success**
```
🎫 CREATING VERIFICATION TOKEN
✅ Token saved to database
✅ Verification email sent successfully
```

**Pattern B: Email Failed (but token saved)**
```
🎫 CREATING VERIFICATION TOKEN
✅ Token saved to database
❌ Failed to send verification email
```

**Pattern C: Exception (token NOT saved)**
```
🎫 CREATING VERIFICATION TOKEN
✅ Token saved to database
ERROR: <exception message>
Registration error: <error>
```

### Step 2: Run Test Script Locally

```bash
source venv/bin/activate

# Test full registration flow
python test_registration_flow.py test-$(date +%s)@example.com

# This will show you exactly where it fails
```

### Step 3: Check Database

```bash
# Run diagnostics
python diagnose_verification_tokens.py

# Look at "Recent Email Verification Tokens"
# Are tokens from today showing up?
```

### Step 4: Test SMTP

```bash
# Test SMTP connection
python test_smtp_connection.py

# If this fails, emails can't be sent
```

---

## 🔧 Potential Fixes

### Fix 1: Make Email Sending Non-Blocking

**Problem:** If email sending fails with exception, it rolls back the entire registration.

**Solution:** Wrap email sending in try-catch so it doesn't affect registration.

```python
# In app/api/v1/auth.py, around line 110
try:
    email_sent = email_service.send_verification_email(
        email=db_user.email,
        token=verification_token.token,
        user_name=user_name
    )
    
    if email_sent:
        logger.info(f"✅ Verification email sent successfully to {db_user.email}")
    else:
        logger.warning(f"⚠️  Failed to send verification email to {db_user.email}")
        # Don't fail registration, user can request resend
except Exception as email_error:
    logger.error(f"❌ Exception sending verification email: {email_error}")
    # Don't re-raise, just log it
    # User is still registered, they can request resend
```

### Fix 2: Check SMTP Credentials

Verify in Render environment variables:
- `SYSTEM_SMTP_HOST`
- `SYSTEM_SMTP_PORT`
- `SYSTEM_SMTP_USERNAME`
- `SYSTEM_SMTP_PASSWORD`
- `SYSTEM_SMTP_USE_TLS`

### Fix 3: Add Retry Logic

If email fails, queue it for retry instead of failing immediately.

---

## 📊 What to Report Back

After checking Render logs, please share:

1. **What logs appear when user registers?**
   - Copy the full log output from registration

2. **Are tokens being created?**
   - Run: `python diagnose_verification_tokens.py`
   - Share the "Recent Email Verification Tokens" section

3. **SMTP test result:**
   - Run: `python test_smtp_connection.py`
   - Does it succeed or fail?

4. **Any error messages in Render logs?**
   - Look for "Registration error:"
   - Look for "SMTPAuthenticationError"
   - Look for any exceptions

---

## 🎯 Next Steps

1. **Check Render logs** during a test registration
2. **Run diagnostics** to see if tokens are being created
3. **Test SMTP** to verify email can be sent
4. **Share findings** so we can pinpoint the exact issue

---

## 📝 Quick Commands

```bash
# Activate environment
source venv/bin/activate

# Check configuration
python check_frontend_url_config.py

# Run full diagnostics
python diagnose_verification_tokens.py

# Test registration flow
python test_registration_flow.py test@example.com

# Test SMTP
python test_smtp_connection.py

# List unverified users
python resend_verification_emails.py
```

---

**The issue is NOT the FRONTEND_URL. We need to find out if:**
1. Tokens are being saved to database
2. Emails are being sent
3. Exceptions are causing rollbacks

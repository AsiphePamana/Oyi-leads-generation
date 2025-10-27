# 📧 RENDER SMTP SETUP GUIDE

**Date:** October 27, 2025 9:05 PM  
**Purpose:** Configure System SMTP for verification emails  
**Status:** ⏳ NEEDS CONFIGURATION

---

## 🎯 **WHAT YOU NEED:**

System SMTP is used for:
- ✉️ Email verification links (registration)
- 🔑 Password reset emails
- 🔔 System notifications

---

## 📋 **STEP 1: GET SMTP CREDENTIALS**

### **Option A: Gmail (Recommended for Testing)**

1. **Enable 2-Factor Authentication:**
   - Go to: https://myaccount.google.com/security
   - Enable "2-Step Verification"

2. **Create App Password:**
   - Go to: https://myaccount.google.com/apppasswords
   - Select app: "Mail"
   - Select device: "Other (Custom name)" → Enter "Oyi Render"
   - Click "Generate"
   - **Copy the 16-character password** (you'll use this below)

3. **Your Credentials:**
   ```
   SYSTEM_SMTP_HOST: smtp.gmail.com
   SYSTEM_SMTP_PORT: 587
   SYSTEM_SMTP_USERNAME: your-email@gmail.com
   SYSTEM_SMTP_PASSWORD: xxxx xxxx xxxx xxxx (the app password)
   SYSTEM_SMTP_USE_TLS: true
   SYSTEM_SMTP_USE_SSL: false
   ```

### **Option B: SendGrid (Recommended for Production)**

1. **Sign up:** https://sendgrid.com/ (Free tier: 100 emails/day)
2. **Create API Key:**
   - Go to Settings → API Keys
   - Create API Key
   - Copy the key

3. **Your Credentials:**
   ```
   SYSTEM_SMTP_HOST: smtp.sendgrid.net
   SYSTEM_SMTP_PORT: 587
   SYSTEM_SMTP_USERNAME: apikey
   SYSTEM_SMTP_PASSWORD: SG.xxxxxxxxxxxxxxx (your API key)
   SYSTEM_SMTP_USE_TLS: true
   SYSTEM_SMTP_USE_SSL: false
   ```

### **Option C: Mailgun**

1. **Sign up:** https://www.mailgun.com/ (Free tier: 5,000 emails/month)
2. **Get SMTP credentials from dashboard**

3. **Your Credentials:**
   ```
   SYSTEM_SMTP_HOST: smtp.mailgun.org
   SYSTEM_SMTP_PORT: 587
   SYSTEM_SMTP_USERNAME: postmaster@your-domain.mailgun.org
   SYSTEM_SMTP_PASSWORD: your-password
   SYSTEM_SMTP_USE_TLS: true
   SYSTEM_SMTP_USE_SSL: false
   ```

---

## 📋 **STEP 2: ADD TO RENDER**

### **Method 1: Via Render Dashboard (Easiest)**

1. **Go to Render Dashboard:**
   - Open: https://dashboard.render.com
   - Click on `oyi-backend-v2r6`

2. **Go to Environment Tab:**
   - Click "Environment" in the left sidebar

3. **Add SMTP Variables:**
   Click "Add Environment Variable" for each:

   **Variable 1:**
   ```
   Key: SYSTEM_SMTP_HOST
   Value: smtp.gmail.com  (or your SMTP host)
   ```

   **Variable 2:**
   ```
   Key: SYSTEM_SMTP_USERNAME
   Value: your-email@gmail.com
   ```

   **Variable 3:** (IMPORTANT - Keep this secret!)
   ```
   Key: SYSTEM_SMTP_PASSWORD
   Value: your-app-password
   ```

4. **Save Changes:**
   - Click "Save Changes"
   - Render will automatically redeploy with new variables

---

## 📋 **STEP 3: PUSH CODE CHANGES**

Now push the updated code with CORS fixes:

```bash
cd ~/Documents/Development/Oyi\ Lead\ Generation/Oyi-backend/Oyi-leads-generation

# Add all fixes
git add render.yaml
git add app/main.py
git add app/core/config.py
git add *.md

# Commit
git commit -m "fix: Add SMTP configuration and CORS fixes

- Add System SMTP environment variables to render.yaml
- Fix CORS with dynamic environment variable support
- Reduce Celery worker memory usage
- Update URLs for Render deployment

Requires: Configure SMTP credentials in Render dashboard"

# Push
git push origin main
```

---

## ⏳ **STEP 4: WAIT FOR DEPLOYMENT**

After pushing AND adding SMTP in Render:
- ⏳ Render detects push
- ⏳ Rebuilds backend with new SMTP config
- ⏳ Redeploys all services
- ✅ **5-10 minutes later:** Ready!

---

## ✅ **STEP 5: TEST REGISTRATION**

### **Test Full Flow:**

1. **Open Registration:**
   ```
   https://oyi-frontend-v2r6.onrender.com/register
   ```

2. **Fill Form:**
   ```
   First Name: John
   Last Name: Doe
   Email: your-test-email@gmail.com
   Company: Test Company
   Password: Test1234!
   ```

3. **Submit:**
   - Click "Create Account"
   - ✅ Should show success message
   - ✅ Check your email for verification link

4. **Verify Email:**
   - Open verification email
   - Click verification link
   - ✅ Email should be verified

5. **Login:**
   ```
   https://oyi-frontend-v2r6.onrender.com/login
   Email: your-test-email@gmail.com
   Password: Test1234!
   ```
   - ✅ Should login successfully!

---

## 🔍 **TROUBLESHOOTING:**

### **Issue 1: Still Getting "Network Error"**

**Check backend logs:**
1. Go to Render → `oyi-backend-v2r6` → Logs
2. Look for SMTP errors
3. Common errors:
   - "Authentication failed" → Wrong password
   - "Connection refused" → Wrong host/port
   - "TLS error" → Check TLS/SSL settings

**Solution:**
- Verify credentials are correct
- For Gmail: Ensure app password (not regular password)
- Check SMTP settings match your provider

### **Issue 2: Email Not Arriving**

**Check:**
1. **Spam folder** - Verification emails often go there
2. **Email logs in Render** - Check if email was sent
3. **SMTP provider dashboard** - Check send logs

**Solution:**
- Add sender to contacts
- Check SMTP provider quotas (not exceeded)
- Verify email address is correct

### **Issue 3: "SMTP not configured" Error**

**Cause:** Environment variables not set in Render

**Solution:**
1. Go to Render → `oyi-backend-v2r6` → Environment
2. Verify all SMTP variables are present:
   - `SYSTEM_SMTP_HOST`
   - `SYSTEM_SMTP_USERNAME`
   - `SYSTEM_SMTP_PASSWORD`
3. Click "Save Changes" if you added them
4. Wait for redeploy

---

## 📊 **VERIFICATION CHECKLIST:**

### **Before Deployment:**
- ✅ SMTP credentials obtained (Gmail/SendGrid/Mailgun)
- ✅ Environment variables added in Render dashboard
- ✅ Code pushed to GitHub

### **After Deployment:**
- ✅ Backend deployed successfully
- ✅ No errors in backend logs
- ✅ Registration form loads
- ✅ Can create account
- ✅ Verification email received
- ✅ Can verify email
- ✅ Can login

---

## 🎯 **WHAT'S CONFIGURED:**

### **In render.yaml:**
```yaml
# System SMTP for verification emails
- key: SYSTEM_SMTP_HOST
  sync: false  # You set this in Render dashboard
- key: SYSTEM_SMTP_PORT
  value: 587
- key: SYSTEM_SMTP_USERNAME
  sync: false  # You set this in Render dashboard
- key: SYSTEM_SMTP_PASSWORD
  sync: false  # You set this in Render dashboard
- key: SYSTEM_SMTP_USE_TLS
  value: true
- key: SYSTEM_SMTP_USE_SSL
  value: false
```

**`sync: false`** means you need to set these values manually in Render dashboard.

---

## 🚀 **QUICK START:**

### **Gmail (5 Minutes):**

1. **Get Gmail App Password:**
   - https://myaccount.google.com/apppasswords
   - Create app password for "Mail"

2. **Add to Render:**
   ```
   SYSTEM_SMTP_HOST = smtp.gmail.com
   SYSTEM_SMTP_USERNAME = your-email@gmail.com
   SYSTEM_SMTP_PASSWORD = xxxx xxxx xxxx xxxx
   ```

3. **Push Code:**
   ```bash
   git add .
   git commit -m "fix: CORS and SMTP setup"
   git push
   ```

4. **Test:**
   - Register new account
   - Check email
   - ✅ Done!

---

## ⚠️ **IMPORTANT NOTES:**

1. **Keep Password Secret:**
   - Never commit SMTP password to GitHub
   - Only add in Render dashboard
   - Use environment variables

2. **Gmail Limits:**
   - Free: ~500 emails/day
   - If exceeded, upgrade to SendGrid/Mailgun

3. **Production:**
   - Use SendGrid or Mailgun for production
   - More reliable than Gmail
   - Better deliverability

---

## 🎉 **SUMMARY:**

**What to Do:**
1. Get SMTP credentials (Gmail/SendGrid/Mailgun)
2. Add to Render dashboard (Environment tab)
3. Push code changes
4. Wait for deployment
5. Test registration

**Then everything will work!** 📧✨

---

**Ready to configure!** 🚀

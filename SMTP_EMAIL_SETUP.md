# 📧 SMTP Email Setup Guide - REAL Email Sending

## ✅ **WHAT WAS FIXED:**

### **Before:** ❌ Mock Email Only (Console Logs)
- Emails were only logged to console
- No actual emails sent
- Sales team never received inquiries

### **After:** ✅ Real SMTP Email Sending
- Emails sent via SMTP when configured
- Falls back to console logging if SMTP not configured
- Sales team receives actual emails

---

## 🔧 **HOW TO ENABLE REAL EMAIL SENDING:**

### **Option 1: Using Gmail (Recommended for Testing)**

1. **Create a `.env` file** in the project root:

```bash
cd /home/asiphepamana/Documents/Development/Oyi\ Lead\ Generation/Oyi-backend/Oyi-leads-generation
nano .env
```

2. **Add these settings:**

```env
# SMTP Configuration for Gmail
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
SMTP_USE_TLS=true
SMTP_USE_SSL=false

# Email Settings
EMAIL_FROM_NAME=OYI Drive
EMAIL_FROM_ADDRESS=your-email@gmail.com
EMAIL_REPLY_TO=sales@sics.co.za
```

3. **Get Gmail App Password:**
   - Go to: https://myaccount.google.com/apppasswords
   - Sign in to your Gmail account
   - Create app password for "Mail"
   - Copy the 16-character password
   - Use this as `SMTP_PASSWORD`

---

### **Option 2: Using Office 365/Outlook**

```env
# SMTP Configuration for Office 365
SMTP_HOST=smtp.office365.com
SMTP_PORT=587
SMTP_USERNAME=your-email@sics.co.za
SMTP_PASSWORD=your-password
SMTP_USE_TLS=true
SMTP_USE_SSL=false

# Email Settings
EMAIL_FROM_NAME=OYI Drive
EMAIL_FROM_ADDRESS=your-email@sics.co.za
EMAIL_REPLY_TO=sales@sics.co.za
```

---

### **Option 3: Using SendGrid (Production)**

```env
# SMTP Configuration for SendGrid
SMTP_HOST=smtp.sendgrid.net
SMTP_PORT=587
SMTP_USERNAME=apikey
SMTP_PASSWORD=your-sendgrid-api-key
SMTP_USE_TLS=true
SMTP_USE_SSL=false

# Email Settings
EMAIL_FROM_NAME=OYI Drive
EMAIL_FROM_ADDRESS=sales@sics.co.za
EMAIL_REPLY_TO=sales@sics.co.za
```

---

## 🚀 **RESTART BACKEND AFTER CONFIGURATION:**

```bash
cd /home/asiphepamana/Documents/Development/Oyi\ Lead\ Generation/Oyi-backend/Oyi-leads-generation
pkill -f "uvicorn|celery"
sleep 2
bash start-all.sh
```

---

## 📊 **CURRENT EMAIL FLOW:**

### **When Contact Form is Submitted:**

1. **Sales Team Email** (SMTP):
   - **To:** sales@sics.co.za
   - **CC:** asiphe.pamana@sics.co.za, lawrence@sics.co.za
   - **Subject:** Enterprise Package Inquiry - [Company Name]
   - **Body:** Full inquiry details

2. **User Confirmation Email** (SMTP):
   - **To:** [User's email from form]
   - **Subject:** Thank You for Your Interest in OYI Drive Enterprise
   - **Body:** Confirmation message

---

## 🔍 **HOW TO VERIFY EMAIL SENDING:**

### **Without SMTP Configured:**
- Check backend logs:
  ```bash
  tail -f nohup.out | grep "SMTP not configured"
  ```
- You'll see: "📧 MOCK EMAIL (SMTP not configured)"

### **With SMTP Configured:**
- Check backend logs:
  ```bash
  tail -f nohup.out | grep "Email sent successfully"
  ```
- You'll see: "✅ Email sent successfully to sales@sics.co.za"

### **If Email Fails:**
- Check backend logs:
  ```bash
  tail -f nohup.out | grep "Failed to send email"
  ```
- You'll see the error details

---

## 🎯 **TESTING EMAIL SETUP:**

### **Test 1: Submit Contact Form**
1. Go to http://localhost:3000/packages
2. Click "Contact Sales" on Enterprise package
3. Fill and submit the form
4. Check backend logs

### **Test 2: Check Email Delivery**
1. Check sales@sics.co.za inbox
2. Check asiphe.pamana@sics.co.za inbox
3. Check lawrence@sics.co.za inbox
4. Check user's email for confirmation

---

## 📧 **EMAIL RECIPIENTS (Configured):**

**Primary:**
- ✉️ sales@sics.co.za

**CC:**
- ✉️ asiphe.pamana@sics.co.za
- ✉️ lawrence@sics.co.za

**Confirmation:**
- ✉️ [User's submitted email]

---

## ⚡ **QUICK SETUP (Gmail Example):**

```bash
# 1. Create .env file
cat > .env << 'EOF'
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-16-char-app-password
SMTP_USE_TLS=true
SMTP_USE_SSL=false
EMAIL_FROM_NAME=OYI Drive
EMAIL_FROM_ADDRESS=your-email@gmail.com
EMAIL_REPLY_TO=sales@sics.co.za
EOF

# 2. Restart backend
pkill -f "uvicorn|celery"
sleep 2
bash start-all.sh

# 3. Test
tail -f nohup.out | grep -E "Email sent|SMTP"
```

---

## 🐛 **TROUBLESHOOTING:**

### **Error: "SMTP not configured"**
- **Cause:** No `.env` file or missing SMTP settings
- **Fix:** Create `.env` file with SMTP configuration

### **Error: "Authentication failed"**
- **Cause:** Wrong username or password
- **Fix:** 
  - For Gmail: Use App Password, not regular password
  - For Office365: Enable "SMTP AUTH" in admin settings

### **Error: "Connection refused"**
- **Cause:** Wrong SMTP host or port
- **Fix:** Verify SMTP_HOST and SMTP_PORT

### **Error: "TLS/SSL handshake failed"**
- **Cause:** Wrong TLS/SSL settings
- **Fix:** For most servers use `SMTP_USE_TLS=true` and `SMTP_USE_SSL=false`

---

## 📝 **CODE CHANGES MADE:**

### **File: `app/core/email.py`**

**Added:**
1. ✅ `_send_smtp_email()` method - Real SMTP sending
2. ✅ Updated `send_enterprise_inquiry()` - Uses SMTP
3. ✅ Updated `send_enterprise_inquiry_confirmation()` - Uses SMTP
4. ✅ Fallback to console logging if SMTP not configured

**Features:**
- Sends to multiple recipients (To + CC)
- Proper email formatting
- Error handling and logging
- Graceful fallback to mock mode

---

## 🎉 **STATUS:**

| Component | Status |
|-----------|--------|
| **Email Service Updated** | ✅ Complete |
| **SMTP Method Added** | ✅ Complete |
| **Enterprise Inquiry** | ✅ Uses SMTP |
| **Confirmation Email** | ✅ Uses SMTP |
| **Fallback to Logging** | ✅ Working |
| **Backend Restart** | ⏳ **PENDING** |
| **SMTP Configuration** | ⏳ **NEEDS SETUP** |

---

## 🔐 **SECURITY NOTES:**

1. **Never commit `.env` file to Git**
   - Already in `.gitignore`
   - Contains sensitive credentials

2. **Use App Passwords for Gmail**
   - Don't use your main Gmail password
   - Use 16-character app-specific password

3. **Rotate Credentials Regularly**
   - Change passwords every 90 days
   - Revoke unused app passwords

---

## ✅ **NEXT STEPS:**

1. **Create `.env` file** with SMTP settings
2. **Restart backend** to load new email service
3. **Test contact form** submission
4. **Verify emails** in sales@sics.co.za inbox

---

## 📞 **SUPPORT:**

**If emails still not working after setup:**
1. Check backend logs: `tail -f nohup.out`
2. Verify SMTP credentials
3. Test SMTP connection manually
4. Check firewall/network settings

---

**Email service is now ready for real email sending! Just configure SMTP and restart.** 🚀

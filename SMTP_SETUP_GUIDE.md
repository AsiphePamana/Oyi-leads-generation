# 📧 SMTP SETUP GUIDE - FIX EMAIL SENDING

## 🔴 **CURRENT ISSUE:**

Emails are **NOT being sent** because SMTP credentials are not configured.

**Symptoms:**
- ❌ Verification emails not received after registration
- ❌ Package request notifications not sent to admins
- ✅ Logs show "📧 MOCK EMAIL" instead of "✅ Email sent"

---

## ✅ **SOLUTION: Configure SMTP**

### **Option 1: Gmail SMTP (Recommended for Testing)**

#### **Step 1: Enable 2-Step Verification**
1. Go to https://myaccount.google.com/security
2. Enable "2-Step Verification"

#### **Step 2: Create App Password**
1. Go to https://myaccount.google.com/apppasswords
2. Select "Mail" and "Other (Custom name)"
3. Name it "Oyi Lead Generation"
4. Click "Generate"
5. **Copy the 16-character password** (e.g., `abcd efgh ijkl mnop`)

#### **Step 3: Create .env File**
```bash
cd /home/asiphepamana/Documents/Development/Oyi\ Lead\ Generation/Oyi-backend/Oyi-leads-generation

# Copy example file
cp .env.example .env

# Edit the file
nano .env
```

#### **Step 4: Add Your Gmail Credentials**

In `.env`, update these lines:
```bash
# Email Configuration
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com          # ← YOUR GMAIL ADDRESS
SMTP_PASSWORD=abcd efgh ijkl mnop           # ← YOUR APP PASSWORD (16 chars)
SMTP_USE_TLS=true
SMTP_USE_SSL=false

# Email Settings
EMAIL_FROM_NAME=Oyi Lead Generator
EMAIL_FROM_ADDRESS=your-email@gmail.com     # ← YOUR GMAIL ADDRESS
EMAIL_REPLY_TO=your-email@gmail.com         # ← YOUR GMAIL ADDRESS
```

**Example:**
```bash
SMTP_USERNAME=john.doe@gmail.com
SMTP_PASSWORD=xxxx xxxx xxxx xxxx
EMAIL_FROM_ADDRESS=john.doe@gmail.com
```

---

### **Option 2: Outlook/Office 365 SMTP**

In `.env`:
```bash
SMTP_HOST=smtp-mail.outlook.com
SMTP_PORT=587
SMTP_USERNAME=your-email@outlook.com
SMTP_PASSWORD=your-password
SMTP_USE_TLS=true
SMTP_USE_SSL=false
```

---

### **Option 3: Other SMTP Providers**

#### **SendGrid**
```bash
SMTP_HOST=smtp.sendgrid.net
SMTP_PORT=587
SMTP_USERNAME=apikey
SMTP_PASSWORD=your-sendgrid-api-key
SMTP_USE_TLS=true
```

#### **Mailgun**
```bash
SMTP_HOST=smtp.mailgun.org
SMTP_PORT=587
SMTP_USERNAME=postmaster@your-domain.mailgun.org
SMTP_PASSWORD=your-mailgun-password
SMTP_USE_TLS=true
```

#### **AWS SES**
```bash
SMTP_HOST=email-smtp.us-east-1.amazonaws.com
SMTP_PORT=587
SMTP_USERNAME=your-aws-smtp-username
SMTP_PASSWORD=your-aws-smtp-password
SMTP_USE_TLS=true
```

---

## 🧪 **TESTING**

### **Step 1: Restart Backend**
```bash
cd /home/asiphepamana/Documents/Development/Oyi\ Lead\ Generation/Oyi-backend/Oyi-leads-generation

# Stop current server (Ctrl+C if running)

# Activate venv
source venv/bin/activate

# Restart server
uvicorn app.main:app --reload
```

### **Step 2: Test Email Sending**

Create a test script:
```python
# test_email.py
from app.core.email import email_service

# Test verification email
success = email_service.send_verification_email(
    email="your-test-email@gmail.com",
    token="test-token-123",
    user_name="Test User"
)

if success:
    print("✅ Email sent successfully!")
else:
    print("❌ Email failed - check SMTP credentials")
```

Run it:
```bash
python test_email.py
```

**Expected Output:**
```
✅ Email sent successfully to your-test-email@gmail.com
```

**If it fails:**
```
❌ SMTP authentication failed: (535, b'5.7.8 Username and Password not accepted')
```
→ Check your credentials in `.env`

---

### **Step 3: Test User Registration**

1. Open frontend: `http://localhost:3000/register`
2. Register a new user
3. Check your email inbox
4. **Expected:** Verification email received ✅

Watch backend logs:
```
INFO:     [Auth] User registered: test@example.com
INFO:     ✅ Email sent successfully to test@example.com
```

---

### **Step 4: Test Package Request**

1. Login as registered user
2. Go to `/packages`
3. Request a package
4. **Expected:** Admin receives email notification ✅

Watch backend logs:
```
INFO:     [Workflow] Package request created: ID 123
INFO:     ✅ Email sent via admin@example.com's SMTP to user@example.com
INFO:     📬 Email queued (ID: 456) to admin@example.com
```

---

## 🔍 **TROUBLESHOOTING**

### **Issue 1: "SMTP not configured" Warning**

**Logs:**
```
WARNING:  System SMTP not configured. Email will only be logged.
```

**Fix:**
- Verify `.env` file exists in project root
- Check `SMTP_USERNAME` and `SMTP_PASSWORD` are filled
- Restart backend server

---

### **Issue 2: SMTP Authentication Failed**

**Error:**
```
❌ SMTP authentication failed for user@gmail.com: (535, b'Username and Password not accepted')
```

**Fixes:**
1. **For Gmail:**
   - Ensure 2-Step Verification is enabled
   - Use App Password (not regular password)
   - Remove spaces from app password

2. **For Outlook:**
   - Enable "Allow less secure apps"
   - Or use App Password

3. **Check credentials:**
   ```bash
   # In .env file
   SMTP_USERNAME=your-actual-email@gmail.com  # Must match exactly
   SMTP_PASSWORD=xxxx xxxx xxxx xxxx          # 16-character app password
   ```

---

### **Issue 3: Connection Timeout**

**Error:**
```
❌ Failed to send email: [Errno 110] Connection timed out
```

**Fixes:**
- Check firewall settings
- Verify SMTP_HOST and SMTP_PORT
- Try different port (587 for TLS, 465 for SSL)
- Check internet connection

---

### **Issue 4: SSL/TLS Errors**

**Error:**
```
❌ SSL: WRONG_VERSION_NUMBER
```

**Fix:**
```bash
# If using port 587, use TLS:
SMTP_PORT=587
SMTP_USE_TLS=true
SMTP_USE_SSL=false

# If using port 465, use SSL:
SMTP_PORT=465
SMTP_USE_TLS=false
SMTP_USE_SSL=true
```

---

## ✅ **VERIFICATION CHECKLIST**

After setup, verify:

- [ ] `.env` file created in project root
- [ ] `SMTP_USERNAME` filled with your email
- [ ] `SMTP_PASSWORD` filled with app password
- [ ] `EMAIL_FROM_ADDRESS` matches `SMTP_USERNAME`
- [ ] Backend restarted after .env changes
- [ ] Test email sent successfully
- [ ] Registration sends verification email
- [ ] Package request sends admin notification
- [ ] Logs show "✅ Email sent" (not "📧 MOCK EMAIL")

---

## 📊 **BEFORE vs AFTER**

### **BEFORE (Current State):**
```
📧 MOCK EMAIL - Email Verification
   To: user@example.com
   ✅ Email logged (mock mode)
```
❌ No actual email sent

### **AFTER (With SMTP Configured):**
```
✅ Email sent successfully to user@example.com
```
✅ Real email delivered to inbox

---

## 🚀 **QUICK START (TL;DR)**

```bash
# 1. Copy .env.example
cp .env.example .env

# 2. Edit .env file
nano .env

# 3. Add Gmail credentials:
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-16-char-app-password

# 4. Restart backend
source venv/bin/activate
uvicorn app.main:app --reload

# 5. Test registration
# → Check email inbox for verification link ✅
```

---

## 📝 **SECURITY NOTES**

1. **Never commit `.env` to git**
   - Already in `.gitignore`
   - Contains sensitive credentials

2. **Use App Passwords**
   - Don't use your main email password
   - Easier to revoke if compromised

3. **Production**
   - Use environment variables
   - Or secrets manager (AWS Secrets Manager, Azure Key Vault)
   - Enable email rate limiting

4. **Gmail Limits**
   - Free: 500 emails/day
   - Workspace: 2000 emails/day
   - Consider SendGrid/Mailgun for production

---

## 📚 **ADDITIONAL RESOURCES**

- Gmail App Passwords: https://support.google.com/accounts/answer/185833
- SendGrid: https://sendgrid.com/
- Mailgun: https://www.mailgun.com/
- AWS SES: https://aws.amazon.com/ses/

---

**Need help?** Check logs in backend terminal for detailed error messages.

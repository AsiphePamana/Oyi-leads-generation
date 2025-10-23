# 🐛 Email Sending Root Cause - SMTP Configuration Issue

## ❌ **PROBLEM: Emails Not Being Sent**

**Timestamp:** October 22, 2025 7:30 PM

---

## 🎯 **ROOT CAUSE IDENTIFIED:**

### **The Real Problem:**
The `EmailService` class uses **global SMTP settings from environment variables**, but the user's SMTP settings are stored **in the database per-user**.

### **What's Happening:**
```
1. User configures SMTP in UI → Saved to database ✅
2. Campaign created → Celery task queued ✅
3. Celery worker picks up task ✅
4. EmailService initialized → Uses .env settings ❌
5. .env SMTP settings are empty/wrong ❌
6. Email send fails: "[Errno -5] No address associated with hostname" ❌
```

---

## 📊 **EVIDENCE:**

### **1. Celery Worker is Running** ✅
```
✅ Worker started with correct queues: -Q campaigns,email,scraping,celery
✅ Tasks being processed
✅ Campaign 6 started successfully
✅ Email batch created
```

### **2. Campaign Started** ✅
```
Campaign ID: 6
Status: scheduled → running
Recipients: 0 → 1 (created email_send record)
```

### **3. Email Sending Failed** ❌
```
[ERROR] Email send failed: 1, Error: [Errno -5] No address associated with hostname
```

### **4. SMTP Settings Mismatch:**

**User's Database Settings:**
```json
{
  "smtp_host": "mail.sics.co.za",
  "smtp_port": 587,
  "smtp_username": "billy@sics.co.za",
  "smtp_password": "********",
  "smtp_use_tls": true
}
```

**EmailService Using (.env):**
```python
# app/services/email_service.py
def __init__(self):
    self.smtp_host = settings.SMTP_HOST  # ← From .env!
    self.smtp_port = settings.SMTP_PORT  # ← From .env!
    self.smtp_username = settings.SMTP_USERNAME  # ← From .env!
    # ...
```

---

## 🔧 **THE FIX:**

### **Option 1: Pass User SMTP Settings to EmailService** (Recommended)

Modify `EmailService` to accept SMTP settings as parameters:

```python
# app/services/email_service.py
class EmailService:
    def __init__(self, user: Optional[User] = None):
        if user and user.smtp_host:
            # Use user's SMTP settings
            self.smtp_host = user.smtp_host
            self.smtp_port = user.smtp_port
            self.smtp_username = user.smtp_username
            self.smtp_password = user.smtp_password
            self.smtp_use_tls = user.smtp_use_tls
            self.smtp_use_ssl = user.smtp_use_ssl
            self.from_name = user.email_from_name
            self.from_address = user.email_from_address
        else:
            # Fallback to global settings
            self.smtp_host = settings.SMTP_HOST
            self.smtp_port = settings.SMTP_PORT
            # ...
```

Then in the email task:

```python
# app/workers/email_tasks.py
@celery_app.task(bind=True)
def send_campaign_batch(self, campaign_id: int, email_send_ids: List[int]):
    # Get campaign creator (user)
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
    user = db.query(User).filter(User.id == campaign.created_by_id).first()
    
    # Initialize email service with user's SMTP settings
    email_service = EmailService(user=user)
    
    # Send emails...
```

### **Option 2: Store SMTP in Organization** (Alternative)

Store SMTP settings at organization level instead of user level, then fetch from organization.

### **Option 3: Global SMTP Only** (Simplest but Limited)

Set global SMTP in `.env` and use for all users:

```bash
# .env
SMTP_HOST=mail.sics.co.za
SMTP_PORT=587
SMTP_USERNAME=billy@sics.co.za
SMTP_PASSWORD=your_password
SMTP_USE_TLS=true
```

---

## 🚀 **IMMEDIATE WORKAROUND:**

Set the SMTP settings in `.env` file to match the user's settings:

```bash
# /path/to/.env
SMTP_HOST=mail.sics.co.za
SMTP_PORT=587
SMTP_USERNAME=billy@sics.co.za
SMTP_PASSWORD=<actual_password>
SMTP_USE_TLS=true
SMTP_USE_SSL=false
EMAIL_FROM_NAME=Dave
EMAIL_FROM_ADDRESS=billy@sics.co.za
```

Then restart the backend:
```bash
# Kill and restart FastAPI
pkill -f "uvicorn"
uvicorn app.main:app --reload --port 8000
```

---

## 📝 **WHAT WE FIXED TODAY:**

### **✅ Fixed:**
1. **Celery Worker Not Running** → Started with correct queues
2. **Queue Routing Issue** → Added `-Q campaigns,email,scraping,celery`
3. **Campaign Not Starting** → Tasks now being processed
4. **Email Batch Creation** → Working correctly

### **❌ Still Broken:**
1. **SMTP Configuration** → EmailService uses .env instead of database
2. **Email Sending** → Fails due to wrong SMTP settings

---

## 🎯 **NEXT STEPS:**

### **Quick Fix (5 minutes):**
1. Add SMTP settings to `.env` file
2. Restart FastAPI backend
3. Test email sending

### **Proper Fix (30 minutes):**
1. Modify `EmailService.__init__()` to accept `user` parameter
2. Update all email tasks to pass user to EmailService
3. Test thoroughly

---

## 📊 **CURRENT STATUS:**

| Component | Status | Details |
|-----------|--------|---------|
| **Celery Worker** | ✅ Running | With correct queues |
| **Campaign Creation** | ✅ Working | Creates successfully |
| **Campaign Starting** | ✅ Working | Celery task executes |
| **Email Batch** | ✅ Working | email_send records created |
| **SMTP Config** | ❌ Broken | Using .env instead of DB |
| **Email Sending** | ❌ Failing | Wrong SMTP settings |

---

## 🔍 **DEBUGGING LOGS:**

### **Celery Worker Output:**
```
[INFO] Starting campaign 6
[INFO] Created 1 email_send records  
[INFO] Queued 1 emails in 1 batches
[INFO] Campaign 6 started successfully
[INFO] Sending batch of 1 emails for campaign 6
[ERROR] Email send failed: 1, Error: [Errno -5] No address associated with hostname
```

### **What This Means:**
- ✅ Campaign logic works
- ✅ Email batching works
- ❌ SMTP connection fails
- ❌ Wrong hostname being used

---

## ✅ **SUMMARY:**

**Problem:** Emails not being sent  
**Root Cause:** EmailService uses .env SMTP settings, not database settings  
**Impact:** HIGH - No emails can be sent  
**Priority:** CRITICAL  
**Fix:** Either update .env or modify EmailService to use user's DB settings

**Quick Workaround:** Add SMTP to .env and restart backend  
**Proper Solution:** Modify EmailService to use user's SMTP from database

---

**Status:** ❌ **SMTP CONFIGURATION MISMATCH**  
**Last Update:** October 22, 2025 7:30 PM  
**Action Required:** Choose fix option and implement

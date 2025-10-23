# 🐛 Email Sending Issues Found

## 🔍 **DIAGNOSIS COMPLETE**

**Timestamp:** October 22, 2025 9:40 PM  
**Status:** ❌ **MULTIPLE ISSUES FOUND**

---

## 📊 **CURRENT STATE:**

```
Campaigns:    5 total
Email Sends:  5 total (should be many more!)
Followups:    10 total
Leads:        41 total
Users:        9 total

Campaign Status:
  - tre (ID:1): RUNNING, 0 emails sent
  - next (ID:2): RUNNING, 0 emails sent
  - Tele (ID:3): RUNNING, 0 emails sent
  - Test2 (ID:4): RUNNING, 0 emails sent
```

---

## ❌ **ISSUES FOUND:**

### **1. BLOCKING TASK CALL (CRITICAL)**
**File:** `app/workers/email_tasks.py:224`
```python
# Line 224 - BLOCKING!
result = task_result.get(timeout=30)
```
**Problem:** Waits for each email to send before continuing  
**Impact:** Celery worker hangs, no emails sent  
**Fix:** Remove `.get()` call, let tasks run async

---

### **2. TEMPLATE REQUIREMENT (CRITICAL)**
**File:** `app/workers/email_tasks.py:64`
```python
if not all([campaign, lead, user, organization, template]):
    raise Exception("Missing required data for email sending")
```
**Problem:** Requires template even if campaign has direct content  
**Impact:** Emails fail if no template selected  
**Fix:** Make template optional

---

### **3. MISSING USER PARAMETER CHECK**
**File:** `app/workers/email_tasks.py:77`
```python
result = email_service.send_email_sync(
    to_email=email_send.recipient_email,
    ...
    reply_to=user.email  # ❓ Does send_email_sync accept user param?
)
```
**Problem:** Need to verify if EmailService accepts user parameter  
**Impact:** User-specific SMTP might not work  
**Fix:** Pass user object to EmailService

---

### **4. CAMPAIGN MODEL MISSING user_id**
**Problem:** Campaign doesn't have `user_id`, only `created_by_id`  
**Impact:** Need to use `created_by_id` instead  
**Fix:** Update all references

---

### **5. LEAD STATUS ENUM ISSUE**
**Error:** `invalid input value for enum leadstatus: "active"`  
**Problem:** Lead status uses enum, 'active' is not valid  
**Impact:** Can't query leads by status  
**Fix:** Use correct enum values (NEW, CONTACTED, etc.)

---

## ✅ **WHAT'S WORKING:**

```
✅ Database tables exist (followups, campaigns, email_sends, leads)
✅ Campaigns are created
✅ start_campaign task is called
✅ EmailSend records are created
✅ Celery worker is running
✅ Redis is connected
✅ Backend API responding
```

---

## ❌ **WHAT'S NOT WORKING:**

```
❌ Emails not being sent
❌ send_campaign_batch has blocking call
❌ Template requirement too strict
❌ User parameter not passed to EmailService
❌ Lead status enum mismatch
```

---

## 🔧 **FIXES NEEDED:**

### **Fix 1: Remove Blocking Call**
```python
# app/workers/email_tasks.py:217-241

# BEFORE (WRONG):
for email_send_id in email_send_ids:
    task_result = send_single_email.delay(email_send_id)
    result = task_result.get(timeout=30)  # ❌ BLOCKS!
    
# AFTER (CORRECT):
for email_send_id in email_send_ids:
    send_single_email.delay(email_send_id)  # ✅ Fire and forget
    results["queued"] += 1
```

---

### **Fix 2: Make Template Optional**
```python
# app/workers/email_tasks.py:58-66

# BEFORE (WRONG):
template = db.query(EmailTemplate).filter(...).first()
if not all([campaign, lead, user, organization, template]):  # ❌ Requires template
    raise Exception("Missing required data")
    
# AFTER (CORRECT):
template = None
if campaign.email_template_id:
    template = db.query(EmailTemplate).filter(...).first()
    
if not all([campaign, lead, user, organization]):  # ✅ Template optional
    raise Exception("Missing required data")
```

---

### **Fix 3: Pass User to EmailService**
```python
# app/workers/email_tasks.py:77

# Check if send_email_sync accepts user parameter
# If not, update EmailService.send_email_sync signature

result = email_service.send_email_sync(
    to_email=email_send.recipient_email,
    ...
    reply_to=user.email,
    user=user  # ✅ Pass user object for SMTP settings
)
```

---

### **Fix 4: Use created_by_id**
```python
# Throughout codebase

# BEFORE:
user = db.query(User).filter(User.id == campaign.user_id).first()

# AFTER:
user = db.query(User).filter(User.id == campaign.created_by_id).first()
```

---

### **Fix 5: Fix Lead Status Enum**
```python
# Check Lead model for correct enum values
# Use LeadStatus enum instead of string 'active'

# BEFORE:
leads = db.query(Lead).filter(Lead.status == 'active')

# AFTER:
from app.models.lead import LeadStatus
leads = db.query(Lead).filter(Lead.status == LeadStatus.NEW)
```

---

## 📋 **VERIFICATION CHECKLIST:**

After fixes:
- [ ] Remove `.get()` call from send_campaign_batch
- [ ] Make template optional in send_single_email
- [ ] Pass user to EmailService
- [ ] Update all campaign.user_id to campaign.created_by_id
- [ ] Fix lead status enum usage
- [ ] Test email sending
- [ ] Verify Celery worker processes tasks
- [ ] Check email_sends table for new records
- [ ] Verify SMTP settings used per user

---

## 🎯 **PRIORITY:**

1. **CRITICAL:** Remove blocking `.get()` call
2. **CRITICAL:** Make template optional
3. **HIGH:** Pass user to EmailService
4. **MEDIUM:** Fix created_by_id references
5. **LOW:** Fix lead status enum

---

**Status:** ❌ **ISSUES IDENTIFIED - FIXES NEEDED**  
**Next:** Apply fixes to email_tasks.py  
**Last Update:** October 22, 2025 9:40 PM

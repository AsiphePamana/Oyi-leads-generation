# 🧪 Manual Testing Guide - All Implementations

## ✅ **COMPREHENSIVE TEST CHECKLIST**

**Timestamp:** October 22, 2025 7:55 PM

---

## 🎯 **WHAT TO TEST:**

1. ✅ Campaign Deletion
2. ✅ Package Quota Enforcement  
3. ✅ User-Specific SMTP
4. ✅ Email Sending with Celery
5. ✅ Organization Context
6. ✅ Toast Notifications

---

## 📋 **PRE-TEST CHECKLIST:**

### **System Status:**
```bash
# Check all services are running:
✅ Backend: http://localhost:8000
✅ Frontend: http://localhost:3001
✅ Redis: redis-cli ping → PONG
✅ Celery Worker: ps aux | grep celery
```

### **Verify Services:**
```bash
# Terminal 1: Backend
cd /path/to/Oyi-leads-generation
source venv/bin/activate
uvicorn app.main:app --reload --port 8000

# Terminal 2: Celery Worker
cd /path/to/Oyi-leads-generation
source venv/bin/activate
celery -A app.core.celery_app worker --loglevel=info -Q campaigns,email,scraping,celery

# Terminal 3: Frontend
cd /path/to/frontend
npm start
```

---

## 🧪 **TEST 1: CAMPAIGN DELETION**

### **Steps:**
1. **Open Browser** → http://localhost:3001
2. **Login** with your credentials
3. **Go to Campaigns** page
4. **Check current count** (e.g., "1 / 2 campaigns used")
5. **Click delete** (trash icon) on any campaign
6. **Confirm deletion**

### **Expected Results:**
- ✅ Success toast appears: "Campaign deleted successfully!"
- ✅ Campaign disappears from list
- ✅ Quota updates (e.g., 1/2 → 0/2)
- ✅ No errors in console
- ✅ Backend logs show: `DELETE /api/v1/campaigns/X HTTP/1.1" 204`

### **Pass Criteria:**
```
✅ HTTP 204 response
✅ Campaign removed from UI
✅ Quota counter updated
✅ Success toast shown
✅ No console errors
```

---

## 🧪 **TEST 2: PACKAGE QUOTA ENFORCEMENT**

### **Steps:**
1. **Check your package** (top of Campaigns page)
   - Example: "Free Trial - 2 campaigns limit"
2. **Create campaigns** until you reach the limit
   - Click "Create Campaign"
   - Fill in details
   - Click "Create"
3. **Try to create one more** (should fail)

### **Expected Results:**
- ✅ Can create up to limit (e.g., 2 campaigns)
- ✅ At limit: "Create Campaign" button disabled
- ✅ Message shown: "Limit reached - Upgrade"
- ✅ Trying to create shows error toast
- ✅ Error toast has "Upgrade Package" button
- ✅ Clicking "Upgrade" navigates to /packages

### **Pass Criteria:**
```
✅ Can create up to quota limit
✅ Cannot exceed quota
✅ Button disabled at limit
✅ Error toast with upgrade option
✅ Upgrade button works
```

---

## 🧪 **TEST 3: USER-SPECIFIC SMTP**

### **Steps:**
1. **Go to Settings** → SMTP Configuration
2. **Verify your SMTP settings** are configured:
   - SMTP Host: mail.sics.co.za
   - SMTP Port: 587
   - Username: billy@sics.co.za
   - From Address: billy@sics.co.za
3. **Note your settings** (you'll verify emails use these)

### **Expected Results:**
- ✅ SMTP settings displayed
- ✅ "Configured" status shown
- ✅ All fields populated

### **Pass Criteria:**
```
✅ SMTP settings exist in database
✅ Settings displayed correctly
✅ is_configured = true
```

---

## 🧪 **TEST 4: EMAIL SENDING WITH CELERY**

### **Steps:**
1. **Create a new campaign:**
   - Name: "Test Email Sending"
   - Select 1 lead
   - Subject: "Test Email"
   - Body: "This is a test"
   - **Check "Send Immediately"**
   - Click "Create"

2. **Watch Celery logs** (Terminal 2):
   ```
   Look for:
   [INFO] Starting campaign X
   [INFO] Created email_send records
   [INFO] Sending email to lead@example.com
   [INFO] Email sent successfully
   ```

3. **Check campaign status:**
   - Refresh Campaigns page
   - Look at campaign status
   - Check "Emails Sent" count

4. **Check recipient inbox:**
   - Go to lead's email
   - Verify email received
   - Check "From" address matches YOUR email

### **Expected Results:**
- ✅ Campaign status changes: scheduled → running → completed
- ✅ "Emails Sent" count increases (0 → 1)
- ✅ Celery logs show email sending
- ✅ Email appears in recipient inbox
- ✅ "From" address is YOUR email (billy@sics.co.za)
- ✅ Email sent from YOUR SMTP server (mail.sics.co.za)

### **Pass Criteria:**
```
✅ Campaign starts automatically
✅ Celery processes task
✅ Email sent successfully
✅ Uses user's SMTP settings
✅ From address is user's email
✅ Recipient receives email
```

---

## 🧪 **TEST 5: ORGANIZATION CONTEXT**

### **Steps:**
1. **Check top navigation** - should show current organization
2. **Create campaign** - should auto-use current organization
3. **Switch organization** (if you have multiple)
4. **Verify campaigns filtered** by organization

### **Expected Results:**
- ✅ Current organization displayed
- ✅ Campaigns filtered by organization
- ✅ Creating campaign uses current org
- ✅ Switching org updates campaign list

### **Pass Criteria:**
```
✅ Organization context working
✅ Campaigns filtered correctly
✅ Auto-selection works
```

---

## 🧪 **TEST 6: TOAST NOTIFICATIONS**

### **Steps:**
Test toasts appear for various actions:

1. **Success toasts:**
   - Create campaign → "Campaign created successfully!"
   - Delete campaign → "Campaign deleted successfully!"
   - Update settings → "Settings saved!"

2. **Error toasts:**
   - Exceed quota → "Campaign limit reached" + Upgrade button
   - Invalid data → Error message
   - Network error → Error message

### **Expected Results:**
- ✅ Toasts appear in top-right corner
- ✅ Success toasts are green
- ✅ Error toasts are red
- ✅ Toasts auto-dismiss after 3-5 seconds
- ✅ Action buttons work (e.g., "Upgrade")

### **Pass Criteria:**
```
✅ Success toasts shown
✅ Error toasts shown
✅ Toasts styled correctly
✅ Auto-dismiss works
✅ Action buttons work
```

---

## 📊 **VERIFICATION CHECKLIST:**

### **Backend Logs:**
```bash
# Check for these in Terminal 1 (Backend):
✅ POST /api/v1/campaigns/ HTTP/1.1" 201 Created
✅ DELETE /api/v1/campaigns/X HTTP/1.1" 204 No Content
✅ GET /api/v1/campaigns/?organization_id=7 HTTP/1.1" 200 OK
✅ No 500 errors
✅ No Python exceptions
```

### **Celery Logs:**
```bash
# Check for these in Terminal 2 (Celery):
✅ [INFO] Starting campaign X
✅ [INFO] Created 1 email_send records
✅ [INFO] Queued 1 emails in 1 batches
✅ [INFO] Sending email to lead@example.com
✅ [INFO] Email sent successfully
✅ No ERROR messages
✅ No task failures
```

### **Browser Console:**
```javascript
// Check for these in Browser DevTools (F12):
✅ No red errors
✅ API calls successful (200, 201, 204)
✅ No CORS errors
✅ No React errors
```

---

## 🎯 **QUICK TEST SEQUENCE:**

### **5-Minute Test:**
```
1. Login → ✅
2. Go to Campaigns → ✅
3. Check quota display → ✅
4. Create campaign → ✅
5. Watch Celery logs → ✅
6. Verify email sent → ✅
7. Delete campaign → ✅
8. Verify deletion → ✅
```

### **Expected Timeline:**
```
0:00 - Login
0:30 - Navigate to Campaigns
1:00 - Create campaign
1:30 - Campaign starts (Celery)
2:00 - Email sending begins
2:30 - Email sent successfully
3:00 - Verify in recipient inbox
4:00 - Delete campaign
4:30 - Verify deletion
5:00 - ✅ All tests complete!
```

---

## ❌ **TROUBLESHOOTING:**

### **If Campaign Doesn't Start:**
```
1. Check Celery worker is running
2. Check Redis is running
3. Check Celery logs for errors
4. Verify campaign status in database
```

### **If Email Doesn't Send:**
```
1. Check SMTP settings configured
2. Check Celery logs for SMTP errors
3. Verify SMTP host/port/credentials
4. Test SMTP connection manually
```

### **If Deletion Fails:**
```
1. Check backend logs for errors
2. Check for foreign key constraints
3. Verify followups table exists
4. Check transaction rollback
```

### **If Quota Not Enforced:**
```
1. Check user has approved package
2. Verify package quotas in database
3. Check backend quota logic
4. Verify frontend quota display
```

---

## 📝 **TEST RESULTS TEMPLATE:**

```
=== TEST RESULTS ===
Date: _______________
Tester: _______________

TEST 1: Campaign Deletion
  Status: [ ] PASS  [ ] FAIL
  Notes: _______________________

TEST 2: Package Quota
  Status: [ ] PASS  [ ] FAIL
  Notes: _______________________

TEST 3: User SMTP
  Status: [ ] PASS  [ ] FAIL
  Notes: _______________________

TEST 4: Email Sending
  Status: [ ] PASS  [ ] FAIL
  Notes: _______________________

TEST 5: Organization Context
  Status: [ ] PASS  [ ] FAIL
  Notes: _______________________

TEST 6: Toast Notifications
  Status: [ ] PASS  [ ] FAIL
  Notes: _______________________

OVERALL: [ ] ALL PASS  [ ] SOME FAIL

Issues Found:
_________________________________
_________________________________
```

---

## ✅ **SUCCESS CRITERIA:**

### **All Tests Must:**
- ✅ Complete without errors
- ✅ Show expected results
- ✅ Display correct UI feedback
- ✅ Update data correctly
- ✅ Log appropriate messages

### **System Must:**
- ✅ Backend running stable
- ✅ Celery processing tasks
- ✅ Redis responding
- ✅ Frontend responsive
- ✅ No console errors

---

## 🎉 **COMPLETION:**

When all tests pass:
1. ✅ Mark all checkboxes
2. ✅ Document any issues
3. ✅ Save test results
4. ✅ System ready for production!

---

**Status:** 📋 **READY FOR MANUAL TESTING**  
**Last Update:** October 22, 2025 7:55 PM  
**Documentation:** `MANUAL_TEST_GUIDE.md`

**🎯 Follow this guide to test all implementations!**

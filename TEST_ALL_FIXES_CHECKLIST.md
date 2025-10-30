# 🧪 COMPREHENSIVE FIX TESTING CHECKLIST

**Date:** October 30, 2025 8:45 PM  
**Status:** All code changes verified in place  
**Action:** Manual testing required

---

## ⚠️ **CRITICAL: FIRST STEP**

### **You MUST log out and log back in!**

Your current session has **expired token (401 errors)**.

**Steps:**
1. Open: `http://192.168.0.145:3000`
2. Click **Profile** (bottom left)
3. Click **Log Out**
4. **Log in:** `vukile@sics.co.za` + password
5. ✅ Fresh token = Ready to test

---

## ✅ **TEST #1: Hunter.io Email Verification Filter**

**What:** Only verified emails should be included in campaigns

**Test Steps:**
1. Go to **Leads** page
2. Check some leads - note which have emails
3. Create a campaign with those leads
4. Backend should filter for verified emails only

**Expected:**
- Backend logs show: `"Filtered leads with valid/verified emails"`
- Only `valid` or `accept_all` emails included
- Leads with `invalid` or `disposable` emails skipped

**How to Verify:**
```bash
# Check backend logs for verification
tail -100 backend.log | grep "valid/verified emails"
```

**Status:** [ ] PASS [ ] FAIL [ ] NOT TESTED

---

## ✅ **TEST #2: Real-Time Polling (5 seconds)**

**What:** Campaigns should update status every 5 seconds

**Test Steps:**
1. Create a new campaign with "Send Immediately"
2. Watch the Campaigns page
3. Status should update: DRAFT → SCHEDULED → RUNNING
4. Updates should appear within 5 seconds

**Expected:**
- Polling starts when campaign status is `scheduled`, `running`, or `sending`
- Frontend polls every 5 seconds (not 10)
- Status changes appear quickly

**How to Verify:**
- Open browser DevTools (F12) → Network tab
- Watch for `/api/v1/campaigns/` requests
- Should see request every 5 seconds

**Status:** [ ] PASS [ ] FAIL [ ] NOT TESTED

---

## ✅ **TEST #3: Comprehensive Logging**

**What:** Every campaign action should be logged

**Test Steps:**
1. Create a campaign
2. Check backend logs

**Expected Logs:**
```
Creating campaign: 'Test Campaign' for organization 17
Campaign config: send_immediately=True, batch_size=50
Campaign 123 created successfully with status: draft
Campaign 123: send_immediately=True, scheduling for immediate start
Campaign 123: Queuing start_campaign Celery task
Campaign 123: Celery task queued with ID: abc-123
Campaign 123: Fetching target leads...
Campaign 123: Found 5 target leads with valid emails
Campaign 123: SMTP connection test passed
Campaign 123: Status updated to RUNNING, total_recipients=5
Campaign 123: Created 5 email send records
Campaign 123: Split into 1 batches of size 50
```

**How to Verify:**
```bash
# Watch logs in real-time
tail -f backend.log | grep "Campaign"
```

**Status:** [ ] PASS [ ] FAIL [ ] NOT TESTED

---

## ✅ **TEST #4: Validation Summary**

**What:** Campaign creation response should show email stats

**Test Steps:**
1. Create campaign via frontend
2. Check browser DevTools → Network → Response

**Expected Response:**
```json
{
  "id": 123,
  "name": "Test Campaign",
  "status": "scheduled",
  "validation_summary": {
    "total_selected": 10,
    "valid_emails": 7,
    "skipped_no_email": 3,
    "skipped_invalid": 0,
    "will_send_to": 7
  }
}
```

**How to Verify:**
- DevTools → Network → Find POST to `/api/v1/campaigns/`
- Check response JSON for `validation_summary`

**Status:** [ ] PASS [ ] FAIL [ ] NOT TESTED

---

## ✅ **TEST #5: SMTP Pre-Flight Test**

**What:** Campaign should test SMTP before starting

**Test Steps:**

### **5A: Valid SMTP (Should Pass)**
1. Ensure your SMTP settings are correct
2. Create campaign with "Send Immediately"
3. Campaign should start successfully

**Expected:**
- Backend log: `"Campaign 123: SMTP connection test passed"`
- Campaign status: RUNNING
- Emails start sending

### **5B: Invalid SMTP (Should Fail Fast)**
1. Go to Profile → SMTP Settings
2. Change password to incorrect value
3. Save
4. Create campaign with "Send Immediately"
5. Campaign should fail immediately

**Expected:**
- Backend log: `"Campaign 123: SMTP test failed - ..."`
- Campaign status: FAILED
- No email records created
- Clear error message

**How to Verify:**
```bash
# Watch for SMTP test
tail -f backend.log | grep "SMTP"
```

**Status:** [ ] PASS [ ] FAIL [ ] NOT TESTED

---

## ✅ **TEST #6: Auto-Pause on High Failure Rate**

**What:** Campaign auto-pauses at >20% failure rate

**Test Steps:**
1. Use invalid SMTP (to force failures)
2. Create campaign with 15+ leads
3. Let it start sending
4. After 10 emails processed, if >20% fail, should auto-pause

**Expected:**
- Backend log: `"Campaign 123 auto-paused due to high failure rate (25.0%)"`
- Campaign status changes to: PAUSED
- WebSocket notification sent to user
- No more emails attempted

**How to Verify:**
```bash
# Monitor failure tracking
tail -f backend.log | grep -E "failure rate|auto-paused"
```

**Status:** [ ] PASS [ ] FAIL [ ] NOT TESTED

---

## 🔍 **ADDITIONAL VERIFICATION**

### **Check System Status:**
```bash
# Verify processes running
ps aux | grep -E "uvicorn|celery.*worker" | grep -v grep | wc -l
# Should show: 9 (1 uvicorn + 8 celery workers)
```

### **Check Code Changes:**
```bash
# Verify Hunter.io filter exists
grep -n "email_verification_status" app/workers/campaign_tasks.py

# Verify 5-second polling
grep -n "5000.*Poll every 5 seconds" frontend/src/pages/Campaigns.tsx

# Verify logging
grep -n "Creating campaign" app/api/v1/campaigns.py

# Verify ValidationSummary
grep -n "class ValidationSummary" app/schemas/campaign.py

# Verify SMTP test
grep -n "def test_connection" app/services/email_service.py

# Verify auto-pause
grep -n "failure_rate.*0.2" app/workers/email_tasks.py
```

### **All checks pass?** ✅

---

## 📊 **TEST RESULTS SUMMARY**

| Test | Status | Notes |
|------|--------|-------|
| #1: Hunter.io Filter | ⬜ | |
| #2: 5s Polling | ⬜ | |
| #3: Logging | ⬜ | |
| #4: Validation Summary | ⬜ | |
| #5A: Valid SMTP | ⬜ | |
| #5B: Invalid SMTP | ⬜ | |
| #6: Auto-Pause | ⬜ | |

---

## 🎯 **QUICK TEST SCENARIO**

**Complete workflow test:**

1. ✅ Log out and log in (fresh token)
2. ✅ Go to Leads page
3. ✅ Select 5 leads with ✓ emails
4. ✅ Click "Create Campaign"
5. ✅ See summary: "5 will receive email"
6. ✅ Create campaign with "Send Immediately"
7. ✅ Campaign appears on list within 5 seconds
8. ✅ Status updates: SCHEDULED → RUNNING
9. ✅ Check backend logs for detailed lifecycle
10. ✅ Emails start sending

**If all pass: System is working!** 🎉

---

## ❌ **IF TESTS FAIL**

### **401 Unauthorized errors:**
- **Solution:** Log out and log in again (token expired)

### **Campaign stays in SCHEDULED:**
- **Check:** Celery workers running
- **Check:** Backend logs for errors

### **No polling happening:**
- **Check:** Browser console for errors
- **Check:** Campaign has active status (scheduled/running/sending)

### **SMTP test fails:**
- **Check:** SMTP settings are correct
- **Check:** SMTP host/port are reachable
- **Test:** `python send_test_email.py`

### **No logs appearing:**
- **Check:** Backend is running with latest code
- **Restart:** `./start-all.sh`

---

## 🚀 **READY TO TEST!**

All code changes are verified in place. The fixes are live because:
- ✅ Uvicorn running with `--reload` (auto-updates)
- ✅ Frontend rebuilt with latest changes
- ✅ All 6 fixes confirmed in codebase

**Start testing now!** Begin with logging out and logging in to get a fresh token.

---

**Testing completed by:** _____________  
**Date:** _____________  
**Overall Status:** [ ] ALL PASS [ ] SOME FAILED [ ] NOT TESTED

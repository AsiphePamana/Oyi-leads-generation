# ✅ QUICK TEST AFTER FRESH LOGIN

**After you log out and log back in, test this:**

---

## 🧪 **1-MINUTE VERIFICATION TEST**

### **Step 1: Verify Authentication**

After logging in, press **F12** in browser:
- Go to **Console tab**
- Type: `localStorage.getItem('access_token')`
- Should show a long token string (not null)

✅ **If you see a token:** Authentication is working

---

### **Step 2: Check API Connection**

Stay in Console, type:
```javascript
fetch('http://192.168.0.145:8000/api/v1/auth/me', {
  headers: {
    'Authorization': `Bearer ${localStorage.getItem('access_token')}`
  }
}).then(r => r.json()).then(console.log)
```

✅ **Expected:** Your user object (not 401 error)

---

### **Step 3: Load Campaigns Page**

1. Click **"Campaigns"** in sidebar
2. Page should load (no 401 errors in console)
3. If you have campaigns, they appear
4. If no campaigns, shows "No campaigns yet" (this is correct!)

✅ **Expected:** Page loads, no 401 errors

---

### **Step 4: Create Test Campaign**

1. Click **"Create Campaign"** or **"Create Your First Campaign"**
2. Wizard should open
3. **Check leads list** - should show your leads with ✓ or ⚠ icons
4. Select some leads (with ✓ emails)
5. Check the blue banner: Should show "X will receive email"
6. Fill in subject and body
7. Toggle "Send Immediately" ON
8. Click "Create"

✅ **Expected:** 
- Campaign creates successfully
- Shows success alert
- Campaign appears in list within 5 seconds
- Status shows: SCHEDULED or RUNNING

---

### **Step 5: Watch Real-Time Updates**

After creating campaign:
1. Keep Campaigns page open
2. Watch the status (refreshes every 5 seconds)
3. Should see: SCHEDULED → RUNNING
4. Recipients count should show (not 0)

✅ **Expected:** Status updates automatically

---

### **Step 6: Check Backend Logs**

```bash
tail -100 backend.log | grep "Campaign"
```

✅ **Expected logs:**
```
Creating campaign: 'Test Campaign'
Campaign 123 created successfully
Campaign 123: Queuing start_campaign Celery task
Campaign 123: Celery task queued with ID: abc-123
Campaign 123: Fetching target leads...
Campaign 123: Found X target leads with valid emails
Campaign 123: SMTP connection test passed
Campaign 123: Status updated to RUNNING
Campaign 123: Created X email send records
```

---

## ❌ **IF IT STILL DOESN'T WORK:**

### **Issue: Still seeing 401 errors**

**Solution:**
```bash
# Check if backend is running
ps aux | grep uvicorn | grep -v grep

# If not running, start it
./start-all.sh
```

---

### **Issue: Campaign creates but stays SCHEDULED**

**Solution:**
```bash
# Check Celery workers
ps aux | grep celery | grep -v grep

# If no workers, start them
celery -A app.core.celery_app worker --loglevel=info &
```

---

### **Issue: No leads in wizard**

**Solution:**
- Go to **Leads** page first
- Generate some leads via **Lead Generation**
- Then create campaign

---

### **Issue: "0 recipients" error**

**Solution:**
- Your selected leads don't have emails
- Only select leads with green ✓ checkmark
- Ignore leads with orange ⚠ (no email)

---

## 🎉 **SUCCESS CRITERIA:**

✅ No 401 errors in console  
✅ Campaigns page loads  
✅ Can create campaign  
✅ Campaign appears in list  
✅ Status updates automatically  
✅ Backend logs show lifecycle  
✅ Emails start sending (check logs)

---

## 📞 **IF ALL TESTS PASS:**

**Congratulations!** All 6 fixes are working:

1. ✅ Hunter.io email verification
2. ✅ 5-second polling
3. ✅ Comprehensive logging
4. ✅ Validation summary
5. ✅ SMTP pre-flight test
6. ✅ Auto-pause on failures

---

## 📞 **IF TESTS FAIL:**

Run this diagnostic:

```bash
# Check all systems
echo "=== BACKEND ===" && ps aux | grep uvicorn | grep -v grep
echo "=== CELERY ===" && ps aux | grep celery | grep -v grep | wc -l
echo "=== RECENT ERRORS ===" && tail -50 backend.log | grep ERROR
echo "=== RECENT 401s ===" && tail -100 backend.log | grep 401 | tail -5
```

Share the output and I'll help debug!

---

**REMEMBER: Log out and log in FIRST before testing anything else!**

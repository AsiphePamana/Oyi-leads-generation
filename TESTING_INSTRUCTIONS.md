# 🧪 TESTING INSTRUCTIONS - Everything We Fixed

**Date:** October 30, 2025 1:25 PM  
**Status:** ✅ Ready to Test

---

## 🎯 WHAT WE FIXED TODAY

1. ✅ **Email Enrichment** - Hunter.io finding emails (60% success rate)
2. ✅ **NULL Email Support** - Saves leads without emails (phone only)
3. ✅ **Database Schema** - Email column nullable
4. ✅ **API Schema** - Pydantic accepts NULL emails
5. ✅ **Celery Workers** - Updated with new code
6. ✅ **CORS Configuration** - Frontend can call backend
7. ✅ **Progress Updates** - Real-time via async/await
8. ✅ **Frontend Types** - TypeScript allows optional emails

---

## 📋 QUICK TEST (5 MINUTES)

### **Step 1: Start Backend**

```bash
cd ~/Documents/Development/Oyi\ Lead\ Generation/Oyi-backend/Oyi-leads-generation
./start-all.sh
```

**Wait for these messages:**
```
🔧 [CORS] Allowed origins configured: [...]
INFO: Uvicorn running on http://0.0.0.0:8000
worker: Ready to accept tasks
```

---

### **Step 2: Open Frontend**

```
http://192.168.0.145:3000
```

**Log in:**
- Email: `vukile@sics.co.za`
- Password: [your password]

---

### **Step 3: Test Lead Generation**

1. Go to: **Lead Generation** (sidebar)
2. Select: **Google Maps Scraping**
3. Fill in:
   - Business Type: `electrician`
   - Location: `Cape Town`
   - Number of Leads: `5`
4. Click: **"Generate Leads"**

**Expected Results:**

✅ **Progress Bar Updates:**
- 0% - "Initializing google_maps scraper..."
- 25% - "Scraping Google Maps..."
- 75% - "Finding and verifying emails..."
- 100% - "Generated 5 leads"

✅ **Time:** ~30 seconds

✅ **Results Table Appears:**
```
┌─────────────────────────────────────┐
│ Generated Leads (5)                 │
├─────────────────────────────────────┤
│ ☑ Company Name 1                    │
│   ✅ Email: info@company1.co.za    │
│   📞 Phone: +27 XX XXX XXXX         │
├─────────────────────────────────────┤
│ ☑ Company Name 2                    │
│   ⚠️  Email: -                       │
│   📞 Phone: +27 XX XXX XXXX         │ ← NO EMAIL = OK!
└─────────────────────────────────────┘
```

---

### **Step 4: Save Leads**

1. Click: **"Save All"** or select some and **"Save Selected"**
2. Should see: "Saved X leads successfully!"

---

### **Step 5: View Saved Leads**

1. Go to: **Leads** (sidebar)
2. Should see: All saved leads
3. Check that:
   - ✅ Leads with emails display correctly
   - ✅ Leads without emails also display (with phone only)
   - ✅ No errors in browser console (F12)

---

## 🧪 COMPREHENSIVE TEST (15 MINUTES)

### **Test 1: Email Enrichment**

**Generate leads from businesses with websites:**

- Business Type: `software company`
- Location: `Cape Town`
- Leads: `5`

**Expected:**
- 70-80% should have emails (tech companies have good web presence)
- Hunter.io finds most emails
- Check email field in results

---

### **Test 2: NULL Email Handling**

**Generate leads from businesses without much web presence:**

- Business Type: `plumber`
- Location: `East London`
- Leads: `5`

**Expected:**
- 40-60% might not have emails
- All leads saved anyway (with phone numbers)
- No validation errors
- No 500 errors

---

### **Test 3: Leads Page**

**Go to Leads page and check:**

✅ All leads display
✅ Search works
✅ Filter by status works
✅ Export button works
✅ No CORS errors in console
✅ No "Failed to load leads" message

---

### **Test 4: Lead Details**

**Click on a lead:**

✅ Modal opens
✅ All fields display
✅ Email field shows email OR "No email"
✅ Phone always shows
✅ Can edit lead
✅ Can add notes

---

### **Test 5: Different Platforms**

**Try each platform (if enabled in your package):**

1. **Google Maps** ✅ (Should work - enabled in Free Trial)
2. **LinkedIn** ⚠️ (Might need upgrade)
3. **Facebook** ⚠️ (Might need upgrade)

---

## 🔍 WHAT TO CHECK FOR

### **✅ Success Indicators:**

1. **Progress bar animates** (not stuck at 0%)
2. **Leads appear** in results table
3. **Some leads have emails** (~60%)
4. **Some leads don't have emails** (~40%) ← This is OK!
5. **All leads can be saved**
6. **Leads page loads** without errors
7. **No validation errors** in backend logs
8. **No CORS errors** in browser console

### **❌ Failure Indicators:**

1. **Progress stuck at 0%** → Check async/await fix
2. **"Failed to load leads"** → Check CORS or authentication
3. **500 Internal Server Error** → Check API schema validation
4. **No leads saved** → Check Celery workers
5. **CORS errors in console** → Check CORS configuration
6. **"Skipping lead..."** in logs → Check Celery has new code

---

## 📊 EXPECTED METRICS

### **Lead Generation Success Rate:**

| Metric | Expected | Notes |
|--------|----------|-------|
| Scraping Success | 100% | All businesses found |
| Email Finding (Hunter.io) | 60-70% | Depends on business type |
| Lead Saving | 100% | All leads saved, with or without email |
| Time per scrape | 20-40s | Apify processing time |

### **API Performance:**

| Endpoint | Expected Response | Time |
|----------|------------------|------|
| GET /api/v1/leads/ | 200 OK | < 500ms |
| POST /api/v1/scraping/google-places | 200 OK | < 1s (returns task ID) |
| GET /api/v1/scraping/status/{id} | 200 OK | < 200ms |

---

## 🐛 TROUBLESHOOTING

### **Issue: "Failed to load leads"**

**Check:**
1. Browser console for errors (F12)
2. CORS headers in Network tab
3. Authentication token exists: `localStorage.getItem('access_token')`

**Fix:**
- If 401 Unauthorized → Log out and log back in
- If CORS error → Restart backend with `./start-all.sh`
- If 500 error → Check backend logs

---

### **Issue: "Progress stuck at 0%"**

**Check:**
1. Backend logs for async errors
2. WebSocket connection in Network tab
3. Celery workers running: `ps aux | grep celery`

**Fix:**
- Restart backend: `./start-all.sh`
- Hard refresh browser: Ctrl+Shift+R

---

### **Issue: "No leads saved"**

**Check:**
1. Celery workers: `ps aux | grep celery`
2. Backend logs: `tail -f logs/celery_new.log`
3. Database: `psql -d oyi_leads -c "SELECT COUNT(*) FROM leads;"`

**Fix:**
- Restart Celery workers
- Check database connection

---

### **Issue: "Validation Error: email should be string"**

**This should be FIXED!** If you still see this:

**Check:**
1. Backend restarted after schema fix?
2. Correct version of code deployed?
3. Browser cache cleared?

**Fix:**
- Restart: `./start-all.sh`
- Clear browser cache
- Hard refresh

---

## 📝 TEST CHECKLIST

**Backend:**
- [ ] Backend starts without errors
- [ ] CORS configured correctly
- [ ] Celery workers active
- [ ] No validation errors in logs

**Lead Generation:**
- [ ] Can select Google Maps platform
- [ ] Progress bar updates in real-time
- [ ] Leads appear after ~30 seconds
- [ ] Some leads have emails
- [ ] Some leads don't have emails (OK!)
- [ ] Can save all leads
- [ ] No 500 errors

**Leads Page:**
- [ ] Page loads without errors
- [ ] All leads display
- [ ] Leads with emails show email
- [ ] Leads without emails show phone
- [ ] Search/filter works
- [ ] Export works
- [ ] Lead details modal works

**Email Enrichment:**
- [ ] Hunter.io finds emails for businesses with websites
- [ ] Email confidence score shown
- [ ] Verified emails marked
- [ ] Businesses without websites saved with phone only

---

## 🎯 SUCCESS CRITERIA

**System is working correctly if:**

1. ✅ Can generate leads from Google Maps
2. ✅ Progress updates in real-time
3. ✅ Leads saved WITH emails (~60%)
4. ✅ Leads saved WITHOUT emails (~40%)
5. ✅ NO validation errors
6. ✅ NO CORS errors
7. ✅ Leads page displays all leads
8. ✅ Can use leads for campaigns

---

## 📈 WHAT'S DIFFERENT NOW

### **Before All Fixes:**
- ❌ Progress stuck at 0%
- ❌ Leads without emails were skipped
- ❌ 40% data loss
- ❌ Validation errors on API
- ❌ CORS blocking frontend
- ❌ Hunter.io not working

### **After All Fixes:**
- ✅ Real-time progress updates
- ✅ All leads saved (email optional)
- ✅ 0% data loss
- ✅ No validation errors
- ✅ CORS configured
- ✅ Hunter.io enriching 60% of leads

---

## 🚀 NEXT STEPS

**After successful testing:**

1. **Generate real leads** for your business
2. **Start email campaigns** (use leads with emails)
3. **Start calling campaigns** (use leads with phones)
4. **Monitor success rates**
5. **Consider upgrading Hunter.io** for better email finding (80-90%)

---

## 📞 IF SOMETHING DOESN'T WORK

**Provide these details:**

1. Screenshot of error
2. Browser console errors (F12 → Console)
3. Backend logs: `tail -100 logs/app.log`
4. Celery logs: `tail -100 logs/celery_new.log`
5. What you were trying to do

---

**Ready to test!** Start with the **Quick Test (5 minutes)** above. 🚀

**Run:** `./start-all.sh` **then open** `http://192.168.0.145:3000`

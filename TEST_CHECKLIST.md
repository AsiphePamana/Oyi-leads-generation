# 🧪 IMPLEMENTATION TEST CHECKLIST

**Date:** November 8, 2025 at 3:47 PM
**Status:** Ready for Testing

---

## ✅ PRE-TEST VERIFICATION

### Services Status:
- ✅ Backend (uvicorn): RUNNING on port 8000
- ✅ Celery Worker: RUNNING (8 workers active)
- ✅ Frontend (Vite): RUNNING on port 3000

### Code Updates Applied:
- ✅ Python cache cleared
- ✅ Celery restarted with fresh code
- ✅ IP address updated to 192.168.0.240
- ✅ Technical jargon removed from UI messages
- ✅ business_name field added to Playwright scraper
- ✅ NAME column added to frontend table
- ✅ PHONE column visible on frontend
- ✅ TypeScript errors fixed
- ✅ httpx for faster email extraction
- ✅ Email validation everywhere

---

## 🧪 TEST PROCEDURE

### Step 1: Access Frontend
```
URL: http://192.168.0.240:3000/lead-generation
```

**Expected:**
- ✅ Page loads without errors
- ✅ Lead Generation form visible
- ✅ Platform selector shows "Google Maps"

---

### Step 2: Start a Test Scrape

**Test Query:**
- Business Type: `hotels`
- Location: `Cape Town, South Africa`
- Max Results: `5`

**Actions:**
1. Enter "hotels" in Business Type field
2. Enter "Cape Town, South Africa" in Location field
3. Set Max Results to 5
4. Click "Generate Leads" button

---

### Step 3: Monitor Progress Messages

**What to Check:**
- ✅ Progress bar appears
- ✅ Status messages are CLEAN (no technical jargon)
- ❌ Should NOT see: "Scraping with Playwright (FREE)"
- ❌ Should NOT see: "Fallback to Apify"
- ✅ Should see: "Batch 1: (0/5 with emails)"
- ✅ Should see: "Batch 1: (3/5 with emails)"

**PASS CRITERIA:**
- No mentions of "Playwright", "Apify", or "Hunter.io" in UI messages
- Only show: "Batch X: (Y/Z with emails)"

---

### Step 4: Verify Generated Leads Table

**Table Columns (in order):**
1. ☑️ Checkbox
2. 👤 NAME (Contact Name)
3. 📧 EMAIL
4. 🏢 COMPANY (Business Name)
5. 📞 PHONE ⭐ Must be visible!
6. 🌐 WEBSITE
7. 📍 LOCATION

**What to Check:**

#### ✅ NAME Column:
- Should show: Real contact names (e.g., "John Smith")
- Should NOT show: "Results Contact" or "Results"
- Format: "First Last" or just first name if last name missing

#### ✅ EMAIL Column:
- Should show: Valid email addresses
- Should NOT show: noreply@, bounce@, or invalid emails
- Format: email@domain.com

#### ✅ COMPANY Column:
- Should show: Real business names (e.g., "The Bay Hotel")
- Should NOT show: "Results" or generic names
- Format: Full business name

#### ✅ PHONE Column: ⭐ IMPORTANT
- Should show: Phone numbers (e.g., "+27 21 438 4444")
- Should NOT show: Empty or "-"
- Format: International or local format

#### ✅ WEBSITE Column:
- Should show: Clickable website URLs
- Should be: Blue and underlined (link style)
- Format: https://domain.com

#### ✅ LOCATION Column:
- Should show: City or full address
- Format: "Cape Town" or "123 Street, Cape Town"

---

### Step 5: Check Backend Logs

Open the terminal running uvicorn and check for:

**Expected Log Messages:**
```
[INFO] 🎭 Using FREE Playwright scraper (no API costs!)
[INFO] 📊 Extracted business: The Bay Hotel
[INFO] 🔍 Searching for email on: https://thebay.co.za
[INFO] 📧 Found 2 email(s) with httpx
[INFO] ✅ Found valid email: reservations@thebay.co.za
[INFO] ✅ Complete lead found: The Bay Hotel (has email + phone)
```

**Should NOT See:**
- ❌ Errors about missing modules
- ❌ "business_name" KeyError
- ❌ "Apify" unless Playwright actually fails

---

### Step 6: Check Celery Logs

**To view Celery logs:**
```bash
tail -f celery.log
# Or check the terminal where Celery is running
```

**Expected:**
```
[INFO] Batch 1: Scraping 10 places (need 5 more with emails)
[INFO] 🎭 Using FREE Playwright scraper (no API costs!)
[INFO] 📧 Found email with httpx
[INFO] ✅ Email validation passed: contact@hotel.com
```

---

## 📊 TEST RESULTS TEMPLATE

### Test Run #1
**Date/Time:** _______________
**Test Query:** hotels in Cape Town, South Africa (5 results)

| Test Item | Expected | Actual | Pass/Fail |
|-----------|----------|--------|-----------|
| Progress messages clean | No "Playwright" text | _______ | ☐ PASS ☐ FAIL |
| NAME column shows | Real contact names | _______ | ☐ PASS ☐ FAIL |
| COMPANY column shows | Real business names | _______ | ☐ PASS ☐ FAIL |
| PHONE column visible | Phone numbers display | _______ | ☐ PASS ☐ FAIL |
| EMAIL validation | Only valid emails | _______ | ☐ PASS ☐ FAIL |
| httpx used first | Logs show httpx attempt | _______ | ☐ PASS ☐ FAIL |
| Playwright fallback | Works if httpx fails | _______ | ☐ PASS ☐ FAIL |
| Overall speed | Faster than before | _______ | ☐ PASS ☐ FAIL |

**Notes:**
_____________________________________________________________________
_____________________________________________________________________
_____________________________________________________________________

---

## 🐛 TROUBLESHOOTING

### Issue: "Results Contact" still showing

**Solution:**
1. Check Celery is using NEW code:
   ```bash
   ps aux | grep celery
   # Should show start time of 15:41 or later
   ```
2. If older, restart Celery:
   ```bash
   pkill -9 -f celery
   cd /home/asiphepamana/Documents/Development/Oyi\ Lead\ Generation/Oyi-backend/Oyi-leads-generation
   source venv/bin/activate
   celery -A app.core.celery_app worker --loglevel=info -Q campaigns,email,scraping,celery &
   ```

### Issue: Technical jargon still showing

**Solution:**
1. Hard refresh browser: Ctrl+Shift+R
2. Clear browser cache
3. Check scraping_tasks.py line 462 should be:
   ```python
   'status': f'Batch {batch_number}: ({leads_with_emails}/{max_results} with emails)'
   ```

### Issue: Phone numbers not showing

**Solution:**
1. Check frontend restarted after TypeScript fix
2. Verify GeneratedLead interface has first_name, last_name
3. Check table has PHONE column header

### Issue: TypeScript errors

**Solution:**
1. Verify GeneratedLead interface (line 35-36) has:
   ```typescript
   first_name?: string;
   last_name?: string;
   ```

---

## ✅ SUCCESS CRITERIA

**All tests PASS if:**

1. ✅ Progress shows: "Batch 1: (X/Y with emails)" (no technical jargon)
2. ✅ NAME column displays real contact names
3. ✅ COMPANY column displays real business names
4. ✅ PHONE column is visible and shows phone numbers
5. ✅ EMAIL column shows only valid, verified emails
6. ✅ Backend logs show httpx being used first
7. ✅ No "Results Contact" or "Results" in the table
8. ✅ Scraping completes faster than before (60-70% improvement)

---

## 📞 MANUAL VERIFICATION STEPS

1. **Open Browser:**
   - Navigate to: http://192.168.0.240:3000/lead-generation

2. **Login** (if required):
   - Email: asiphe.pamana@sics.co.za
   - Password: Oyintando@33

3. **Perform Test Scrape:**
   - Business Type: "hotels"
   - Location: "Cape Town, South Africa"
   - Max Results: 5
   - Click "Generate Leads"

4. **Watch Progress:**
   - Monitor status messages (should be clean)
   - Wait for completion

5. **Verify Results Table:**
   - Check all 7 columns are visible
   - Verify real names/companies
   - Confirm phone numbers showing

6. **Check Logs:**
   - Backend terminal: Look for Playwright messages
   - Celery terminal: Look for httpx messages

7. **Take Screenshots:**
   - Progress messages
   - Final results table
   - Backend logs

---

## 📝 NOTES

- All services are running and ready
- Code has been updated and caches cleared
- Frontend may need manual restart if changes not visible
- Test with small batch (5 results) for quick verification
- Scale up to 20 results after initial success

---

**Test Performed By:** _______________
**Date:** _______________
**Overall Result:** ☐ PASS ☐ FAIL
**Comments:** _____________________________________________________________________

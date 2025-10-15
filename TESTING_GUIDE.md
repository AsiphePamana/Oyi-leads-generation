# 🧪 Comprehensive Testing Guide

**Date:** October 15, 2025  
**Purpose:** Test all CRUD operations and backend API integration

---

## 🚀 **STEP 1: Start the Servers**

### **Terminal 1: Start Backend**

```bash
cd ~/Documents/Development/Oyi\ Lead\ Generation/Oyi-backend/Oyi-leads-generation
source venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Expected Output:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

**Verify Backend:**
- Open browser: http://localhost:8000/docs
- You should see FastAPI Swagger documentation
- Check health: http://localhost:8000/health
- Should return: `{"status":"healthy","service":"oyi-backend"}`

---

### **Terminal 2: Start Frontend**

```bash
cd ~/Documents/Development/Oyi\ Lead\ Generation/Oyi-backend/Oyi-leads-generation/frontend
npm run dev
```

**Expected Output:**
```
VITE v5.x.x  ready in xxx ms

➜  Local:   http://localhost:3000/
➜  Network: use --host to expose
➜  press h + enter to show help
```

**Verify Frontend:**
- Open browser: http://localhost:3000
- You should see the login page

---

## 🧪 **STEP 2: Test Authentication**

### **Login Test:**

1. Navigate to: http://localhost:3000/login
2. Enter credentials:
   - Email: `admin@sics.coza`
   - Password: `TestPassword123`
3. Click "Sign In"

**Expected Result:**
- ✅ Redirects to dashboard
- ✅ Shows user name in sidebar
- ✅ Navigation menu visible

**If Login Fails:**
- Check backend logs for errors
- Verify database is running
- Check if user exists in database

---

## 📧 **STEP 3: Test Templates (CRUD Operations)**

### **3.1 View Templates Page**

1. Click "Templates" in sidebar
2. Navigate to: http://localhost:3000/templates

**Expected Result:**
- ✅ Page loads without errors
- ✅ Shows template grid (may be empty initially)
- ✅ Shows stats cards (Total Templates, Cold Outreach, etc.)
- ✅ Search and filter controls visible

**Check Browser Console:**
- Open DevTools (F12)
- Go to Console tab
- Should see: `GET http://localhost:8000/email-templates/` with status 200

---

### **3.2 Create Template**

1. Click "Create Template" button
2. Fill in the form:
   - **Name:** "Test Template - Cold Outreach"
   - **Category:** "Cold Outreach"
   - **Subject:** "Transform {company_name}'s Digital Presence"
   - **Body:**
     ```
     Hi {first_name},

     I noticed {company_name} is doing great work in the {industry} space.

     At SICS Digital Agency, we specialize in helping businesses like yours grow their online presence.

     Would you be open to a quick 15-minute call to discuss how we can help?

     Best regards,
     SICS Digital Agency Team
     ```

3. Click common variables to insert them:
   - Click `{company_name}` button
   - Click `{first_name}` button
   - Click `{industry}` button

4. Click "Create Template"

**Expected Result:**
- ✅ Modal closes
- ✅ New template appears in grid
- ✅ Template shows correct name, category, subject
- ✅ Variables displayed as tags

**Check Browser Console:**
- Should see: `POST http://localhost:8000/email-templates/` with status 200
- Response should contain the created template with an ID

**Verify in Database:**
```bash
# In a new terminal
cd ~/Documents/Development/Oyi\ Lead\ Generation/Oyi-backend/Oyi-leads-generation
PGPASSWORD='OyiLeads2025!Secure' psql -h localhost -U oyi_leads_user -d oyi_leads_db -c "SELECT id, name, category, subject FROM email_templates ORDER BY created_at DESC LIMIT 5;"
```

---

### **3.3 Edit Template**

1. Find the template you just created
2. Click "Edit" button (pencil icon)
3. Modify the name: "Test Template - Cold Outreach (Updated)"
4. Click "Update Template"

**Expected Result:**
- ✅ Modal closes
- ✅ Template name updates in grid
- ✅ Changes reflected immediately

**Check Browser Console:**
- Should see: `PUT http://localhost:8000/email-templates/{id}` with status 200

---

### **3.4 Duplicate Template**

1. Find your template
2. Click "Duplicate" button (copy icon)

**Expected Result:**
- ✅ New template appears with "(Copy)" suffix
- ✅ All content duplicated
- ✅ New template has different ID

**Check Browser Console:**
- Should see: `POST http://localhost:8000/email-templates/{id}/duplicate` with status 200

---

### **3.5 Delete Template**

1. Find one of the templates
2. Click "Delete" button (trash icon)
3. Confirm deletion in dialog

**Expected Result:**
- ✅ Template removed from grid
- ✅ Stats updated (total count decreases)

**Check Browser Console:**
- Should see: `DELETE http://localhost:8000/email-templates/{id}` with status 200

---

### **3.6 Search and Filter**

1. Create 2-3 more templates with different categories
2. Use search box: Type template name
3. Use category filter: Select "Cold Outreach"

**Expected Result:**
- ✅ Search filters templates by name/subject
- ✅ Category filter shows only matching templates
- ✅ "All Templates" shows everything

---

## 🚀 **STEP 4: Test Campaigns (CRUD Operations)**

### **4.1 View Campaigns Page**

1. Click "Campaigns" in sidebar
2. Navigate to: http://localhost:3000/campaigns

**Expected Result:**
- ✅ Page loads without errors
- ✅ Shows campaign list (may be empty initially)
- ✅ Shows stats cards (Total Campaigns, Emails Sent, etc.)

**Check Browser Console:**
- Should see: `GET http://localhost:8000/campaigns/` with status 200

---

### **4.2 Create Campaign (3-Step Wizard)**

1. Click "Create Campaign" button
2. **Step 1: Campaign & Leads**
   - Name: "Test Campaign - Q4 Outreach"
   - Select 2-3 leads from the list
   - Click "Next"

**Expected Result:**
- ✅ Next button disabled until name entered and leads selected
- ✅ Shows selected count (e.g., "2 selected")
- ✅ Proceeds to Step 2

3. **Step 2: Email Content**
   - Option A: Click a template to use it
   - Option B: Write custom email:
     - Subject: "Quick question about {company_name}"
     - Body: "Hi {first_name}, I wanted to reach out..."
   - Click "Next"

**Expected Result:**
- ✅ Template selection fills subject/body
- ✅ Next button disabled until subject and body filled
- ✅ Proceeds to Step 3

4. **Step 3: Review & Send**
   - Review campaign summary
   - Choose "Send immediately" or "Schedule for later"
   - If scheduling, select date/time
   - Click "Send Campaign" or "Schedule Campaign"

**Expected Result:**
- ✅ Shows campaign summary (name, recipients, subject)
- ✅ Shows email preview
- ✅ Modal closes
- ✅ New campaign appears in list

**Check Browser Console:**
- Should see: `POST http://localhost:8000/campaigns/` with status 200
- Response should contain campaign with status "sending" or "scheduled"

**Verify in Database:**
```bash
PGPASSWORD='OyiLeads2025!Secure' psql -h localhost -U oyi_leads_user -d oyi_leads_db -c "SELECT id, name, subject, status, total_recipients FROM campaigns ORDER BY created_at DESC LIMIT 5;"
```

---

### **4.3 Send Campaign (Draft)**

1. Create another campaign but choose "Schedule for later"
2. This creates a draft campaign
3. Find the draft campaign in the list
4. Click "Send" button
5. Confirm sending

**Expected Result:**
- ✅ Status changes from "draft" to "sending"
- ✅ Confirmation dialog appears
- ✅ Campaign updates in list

**Check Browser Console:**
- Should see: `POST http://localhost:8000/campaigns/{id}/send` with status 200

**Note:** Actual emails won't send without SMTP configured

---

### **4.4 Pause Campaign**

1. Find a campaign with status "sending"
2. Click "Pause" button

**Expected Result:**
- ✅ Status changes to "paused"
- ✅ Status badge color changes
- ✅ Pause button becomes Play button

**Check Browser Console:**
- Should see: `POST http://localhost:8000/campaigns/{id}/pause` with status 200

---

### **4.5 Resume Campaign**

1. Find the paused campaign
2. Click "Play" button

**Expected Result:**
- ✅ Status changes back to "sending"
- ✅ Play button becomes Pause button

**Check Browser Console:**
- Should see: `POST http://localhost:8000/campaigns/{id}/resume` with status 200

---

### **4.6 Delete Campaign**

1. Find a campaign
2. Click "Delete" button (trash icon)
3. Confirm deletion

**Expected Result:**
- ✅ Campaign removed from list
- ✅ Stats updated

**Check Browser Console:**
- Should see: `DELETE http://localhost:8000/campaigns/{id}` with status 200

---

## ⚠️ **STEP 5: Test Error Handling**

### **5.1 Backend Offline Test**

1. In Terminal 1, stop the backend (Ctrl+C)
2. In browser, refresh Templates page
3. Try to create a template

**Expected Result:**
- ✅ Error banner appears: "Error loading templates"
- ✅ Shows error message: "Failed to load templates"
- ✅ "Retry" button visible
- ✅ Page doesn't crash

4. Restart backend in Terminal 1
5. Click "Retry" button

**Expected Result:**
- ✅ Error banner disappears
- ✅ Templates load successfully

---

### **5.2 Invalid Data Test**

1. Try to create a template with empty name
2. Try to create a campaign without selecting leads

**Expected Result:**
- ✅ Form validation prevents submission
- ✅ Required field indicators shown
- ✅ "Next" or "Create" buttons disabled

---

## 🗄️ **STEP 6: Verify Database Persistence**

### **6.1 Check Templates in Database**

```bash
PGPASSWORD='OyiLeads2025!Secure' psql -h localhost -U oyi_leads_user -d oyi_leads_db

-- View all templates
SELECT id, name, category, subject, created_at 
FROM email_templates 
ORDER BY created_at DESC;

-- Count templates
SELECT COUNT(*) as total_templates FROM email_templates;

-- View template with variables
SELECT id, name, variables FROM email_templates WHERE id = 1;
```

---

### **6.2 Check Campaigns in Database**

```sql
-- View all campaigns
SELECT id, name, subject, status, total_recipients, sent_count, created_at 
FROM campaigns 
ORDER BY created_at DESC;

-- Count campaigns by status
SELECT status, COUNT(*) as count 
FROM campaigns 
GROUP BY status;

-- View campaign details
SELECT * FROM campaigns WHERE id = 1;
```

---

### **6.3 Restart Test (Persistence Check)**

1. Stop both backend and frontend (Ctrl+C in both terminals)
2. Restart both servers
3. Login again
4. Navigate to Templates page

**Expected Result:**
- ✅ All previously created templates still visible
- ✅ All data persisted correctly

5. Navigate to Campaigns page

**Expected Result:**
- ✅ All previously created campaigns still visible
- ✅ Stats reflect actual data

---

## 📊 **STEP 7: Performance & UI Tests**

### **7.1 Loading States**

1. With backend running, navigate to Templates
2. Observe loading spinner
3. Navigate to Campaigns
4. Observe loading spinner

**Expected Result:**
- ✅ Loading spinner appears briefly
- ✅ Data loads smoothly
- ✅ No flickering or layout shifts

---

### **7.2 Responsive Design**

1. Resize browser window to mobile size (< 768px)
2. Check Templates page
3. Check Campaigns page

**Expected Result:**
- ✅ Layout adapts to mobile
- ✅ Cards stack vertically
- ✅ Navigation works
- ✅ Modals are scrollable

---

### **7.3 Multiple Operations**

1. Create 5 templates rapidly
2. Edit 2 templates
3. Delete 1 template
4. Create 3 campaigns

**Expected Result:**
- ✅ All operations complete successfully
- ✅ No race conditions
- ✅ UI stays responsive
- ✅ Data consistency maintained

---

## ✅ **TEST CHECKLIST**

### **Templates:**
- [ ] View templates page
- [ ] Create template
- [ ] Edit template
- [ ] Duplicate template
- [ ] Delete template
- [ ] Search templates
- [ ] Filter by category
- [ ] Error handling (backend offline)
- [ ] Database persistence

### **Campaigns:**
- [ ] View campaigns page
- [ ] Create campaign (3-step wizard)
- [ ] Send campaign
- [ ] Pause campaign
- [ ] Resume campaign
- [ ] Delete campaign
- [ ] Error handling (backend offline)
- [ ] Database persistence

### **General:**
- [ ] Authentication works
- [ ] Navigation works
- [ ] Loading states appear
- [ ] Error messages clear
- [ ] Retry buttons work
- [ ] Data persists after restart
- [ ] Responsive design works
- [ ] No console errors

---

## 🐛 **COMMON ISSUES & SOLUTIONS**

### **Issue: "Failed to load templates"**
**Solution:**
- Check backend is running on port 8000
- Check `frontend/.env` has correct API URL
- Check CORS settings in backend

### **Issue: "Network Error"**
**Solution:**
- Verify backend URL: http://localhost:8000
- Check browser console for CORS errors
- Restart both servers

### **Issue: Templates/Campaigns not appearing**
**Solution:**
- Check database connection
- Verify user is logged in
- Check browser console for API errors
- Check backend logs for errors

### **Issue: Modal doesn't close after save**
**Solution:**
- Check browser console for errors
- Verify API returned success (200)
- Check if error was thrown in catch block

---

## 📝 **TEST RESULTS TEMPLATE**

```
Date: _______________
Tester: _______________

TEMPLATES:
✅/❌ Create: _______
✅/❌ Edit: _______
✅/❌ Delete: _______
✅/❌ Duplicate: _______
✅/❌ Search: _______
✅/❌ Filter: _______

CAMPAIGNS:
✅/❌ Create: _______
✅/❌ Send: _______
✅/❌ Pause: _______
✅/❌ Resume: _______
✅/❌ Delete: _______

ERROR HANDLING:
✅/❌ Backend offline: _______
✅/❌ Invalid data: _______
✅/❌ Retry works: _______

PERSISTENCE:
✅/❌ Data saved: _______
✅/❌ Data loads after restart: _______

NOTES:
_______________________________
_______________________________
```

---

## 🎯 **SUCCESS CRITERIA**

**All tests pass if:**
- ✅ All CRUD operations work
- ✅ Data persists in database
- ✅ Error handling works
- ✅ No console errors
- ✅ UI is responsive
- ✅ Loading states appear
- ✅ No data loss

**Ready for next phase if:**
- ✅ All above criteria met
- ✅ No critical bugs found
- ✅ Performance acceptable
- ✅ User experience smooth

---

**Good luck with testing! 🚀**

# 🚀 Fix CORS on Render - Quick Guide

**Issue:** Super admin pages are blank because API requests are blocked by CORS

**Solution:** Add production frontend URL to ALLOWED_ORIGINS environment variable

---

## ⚡ **QUICK FIX (5 minutes)**

### **Step 1: Go to Render Dashboard**

1. Open: https://dashboard.render.com
2. Login to your account
3. Find service: **oyi-backend-v2r6**
4. Click on it

### **Step 2: Update Environment Variable**

1. Click on **"Environment"** tab in the left sidebar
2. Look for `ALLOWED_ORIGINS` variable
   - If it exists, click **Edit**
   - If it doesn't exist, click **Add Environment Variable**

3. Set the value to:
   ```
   https://oyi-frontend-v2r6.onrender.com,http://localhost:3000,http://localhost:3001,http://localhost:5173,http://127.0.0.1:3000,http://127.0.0.1:3001,http://127.0.0.1:5173
   ```

4. Click **Save Changes**

### **Step 3: Wait for Redeploy**

- Render will automatically redeploy the backend
- Wait 2-3 minutes for deployment to complete
- Look for "Live" status

### **Step 4: Test**

1. Go to: https://oyi-frontend-v2r6.onrender.com/super-admin/dashboard
2. Open browser DevTools (F12)
3. Go to Console tab
4. Refresh the page (Ctrl+F5)
5. Check for:
   - ✅ No CORS errors
   - ✅ Data loading in dashboard
   - ✅ 200 OK responses in Network tab

---

## 📸 **VISUAL GUIDE**

### **Finding Environment Tab:**

```
Render Dashboard
  └── Your Services
       └── oyi-backend-v2r6
            ├── Logs
            ├── Shell
            ├── Environment  ← Click here
            ├── Settings
            └── ...
```

### **Adding/Editing Variable:**

```
Environment Variables
┌─────────────────────────────────────────────────────────┐
│ Key: ALLOWED_ORIGINS                                    │
│                                                         │
│ Value:                                                  │
│ https://oyi-frontend-v2r6.onrender.com,                │
│ http://localhost:3000,http://localhost:3001,...        │
│                                                         │
│ [Save Changes]                                          │
└─────────────────────────────────────────────────────────┘
```

---

## ✅ **VERIFICATION**

### **Before Fix:**

Browser Console:
```
❌ Access-Control-Allow-Origin header is missing
❌ CORS policy: No 'Access-Control-Allow-Origin' header
❌ Failed to load resource
```

Dashboard:
```
❌ Overview tab: Blank
❌ Package Management: No packages
❌ System Stats: Empty
```

### **After Fix:**

Browser Console:
```
✅ 200 OK /api/v1/super-admin/dashboard/stats
✅ 200 OK /api/v1/super-admin/users
✅ 200 OK /api/v1/super-admin/packages
```

Dashboard:
```
✅ Overview tab: Shows statistics
✅ Package Management: Lists all packages
✅ System Stats: Displays metrics
✅ All pages working!
```

---

## 🔍 **TROUBLESHOOTING**

### **Issue: Still seeing CORS errors**

**Solution:**
1. Clear browser cache (Ctrl+Shift+Delete)
2. Close all browser tabs
3. Open new tab in incognito mode
4. Try again

### **Issue: Environment variable not saving**

**Solution:**
1. Make sure you clicked "Save Changes"
2. Check that the value has no extra spaces
3. Verify the comma-separated format is correct
4. Try removing and re-adding the variable

### **Issue: Backend not redeploying**

**Solution:**
1. Go to backend service on Render
2. Click "Manual Deploy" → "Deploy latest commit"
3. Wait for deployment to complete

### **Issue: Still blank after fix**

**Check:**
1. Backend logs for errors
2. Network tab for failed requests
3. Authorization header in requests
4. Token in localStorage

---

## 📋 **COMPLETE ENVIRONMENT VARIABLES**

Make sure these are set on Render:

```bash
# Required
DATABASE_URL=postgresql://...
SECRET_KEY=your-secret-key
ALLOWED_ORIGINS=https://oyi-frontend-v2r6.onrender.com,http://localhost:3000,...

# Email
SALES_CONTACT_EMAIL=sales@sics.co.za
SUPPORT_EMAIL=support@sics.co.za
SALES_EMAIL=sales@sics.co.za

# Optional (if using external APIs)
APIFY_API_KEY=your-apify-key
HUNTER_API_KEY=your-hunter-key
OPENAI_API_KEY=your-openai-key
```

---

## 🎯 **EXPECTED RESULT**

After fixing CORS, all super admin pages will work:

1. **Dashboard**
   - Shows user statistics
   - Shows organization count
   - Shows lead/campaign/email stats
   - Charts and graphs display

2. **Package Management**
   - Lists all 4 packages (Starter, Professional, Enterprise, Custom)
   - Can create/edit packages
   - Shows package details

3. **Package Requests**
   - Lists pending requests
   - Can approve/decline
   - Shows request history

4. **API Usage**
   - Shows API usage stats
   - Displays quotas
   - API keys configuration

5. **Trial Management**
   - Shows active trials
   - Expiring trials
   - Conversion rate

6. **Super Admin Invites**
   - Lists current super admins
   - Can invite new admins
   - Manage invitations

7. **System Stats**
   - System-wide metrics
   - Performance data
   - Usage statistics

8. **All Users**
   - Complete user list
   - User management
   - Activity tracking

---

## 🎉 **SUCCESS!**

Once CORS is fixed:
- ✅ All API requests work
- ✅ All pages load data
- ✅ No console errors
- ✅ Super admin fully functional

---

**Time to fix:** 5 minutes  
**Difficulty:** Easy  
**Impact:** Fixes all blank pages  

**Next:** After fixing CORS, commit the `.env.example` update:

```bash
git add .env.example
git commit -m "Add ALLOWED_ORIGINS to env example"
git push origin main
```

---

**Created:** November 4, 2025, 2:35 PM  
**For:** Production Render deployment  
**Issue:** CORS blocking API requests  
**Fix:** Update ALLOWED_ORIGINS environment variable

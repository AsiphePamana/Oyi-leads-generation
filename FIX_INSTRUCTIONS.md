# 🎯 SIMPLE FIX INSTRUCTIONS

## 🔴 **THE PROBLEM:**

Your frontend environment variable has `/api/v1` in it, but your code ALSO adds `/api/v1`, creating a duplicate!

```
❌ CURRENT SITUATION:

VITE_API_URL = "https://oyi-backend-v2r6.onrender.com/api/v1"
                                                        ^^^^^^^^ (This is the problem!)

Frontend code: fetch(`${apiBaseUrl}/api/v1/super-admin/packages`)
                                     ^^^^^^^^ (This adds it again!)

Result: https://oyi-backend-v2r6.onrender.com/api/v1/api/v1/super-admin/packages
                                                      ^^^^^^^^^^^^^^ DUPLICATE!
```

---

## ✅ **THE FIX:**

Remove `/api/v1` from the environment variable:

```
✅ CORRECT SETUP:

VITE_API_URL = "https://oyi-backend-v2r6.onrender.com"
                                                      (No /api/v1 here!)

Frontend code: fetch(`${apiBaseUrl}/api/v1/super-admin/packages`)
                                     ^^^^^^^^ (Adds it once)

Result: https://oyi-backend-v2r6.onrender.com/api/v1/super-admin/packages
                                              ^^^^^^^^^^^^^^^^ CORRECT!
```

---

## 📝 **STEP-BY-STEP FIX:**

### **Step 1: Fix Frontend Environment Variable** ⏳

1. **Go to Render Dashboard:**
   - URL: https://dashboard.render.com
   - Login with your credentials

2. **Select Frontend Service:**
   - Click on: `oyi-frontend-v2r6`

3. **Go to Environment Tab:**
   - Click: "Environment" in the left sidebar

4. **Find VITE_API_URL:**
   - Look for: `VITE_API_URL`
   - Current value: `https://oyi-backend-v2r6.onrender.com/api/v1`

5. **Edit the Variable:**
   - Click: Edit button
   - Change to: `https://oyi-backend-v2r6.onrender.com`
   - Remove: `/api/v1` from the end
   - Click: Save Changes

6. **Wait for Redeploy:**
   - Render will automatically redeploy (2-3 minutes)
   - Watch the logs for "Build successful"

---

### **Step 2: Fix User Quotas** ⏳

1. **Go to Backend Service:**
   - In Render Dashboard
   - Click on: `oyi-backend-v2r6`

2. **Open Shell:**
   - Click: "Shell" tab
   - Wait for shell to connect

3. **Run Fix Script:**
   ```bash
   python fix_subscription_issue.py
   ```

4. **Review Output:**
   - Should show: Approved package requests
   - Should show: Organizations with packages
   - Should show: "✅ Fixed!" for any quota issues

---

### **Step 3: Verify Everything Works** ⏳

1. **Clear Browser Cache:**
   - Press: `Ctrl + Shift + Delete` (Windows/Linux)
   - Press: `Cmd + Shift + Delete` (Mac)
   - Select: "Cached images and files"
   - Click: Clear data

2. **Test Super Admin Package Management:**
   - Go to: https://oyi-frontend-v2r6.onrender.com/super-admin/packages
   - Login as: asiphe.pamana@sics.co.za
   - Expected: See all 4 packages (Starter, Professional, Business, Enterprise)
   - Expected: No blank page
   - Expected: No 404 errors in console

3. **Test User Lead Generation:**
   - Go to: https://oyi-frontend-v2r6.onrender.com/lead-generation
   - Expected: "Maximum: 500 (based on your quota)"
   - Expected: No "Upgrade to Generate Leads" lock
   - Expected: Can generate leads

---

## 🎯 **EXPECTED RESULTS:**

### **Before Fix:**
```
❌ Super Admin Package Management: Blank page
❌ Console: 404 Not Found /api/v1/api/v1/super-admin/packages
❌ User Quota: Maximum 0 (based on your quota)
❌ Lead Generation: Locked with "Upgrade" message
```

### **After Fix:**
```
✅ Super Admin Package Management: Shows all packages
✅ Console: 200 OK /api/v1/super-admin/packages
✅ User Quota: Maximum 500 (based on your quota)
✅ Lead Generation: Unlocked and functional
```

---

## 🔍 **TROUBLESHOOTING:**

### **If Super Admin page still blank after Step 1:**

1. **Check environment variable was saved:**
   - Go back to Render → oyi-frontend-v2r6 → Environment
   - Verify: `VITE_API_URL` = `https://oyi-backend-v2r6.onrender.com` (no /api/v1)

2. **Check deployment completed:**
   - Go to: Events tab
   - Look for: "Deploy live" status
   - If stuck: Click "Manual Deploy" → "Deploy latest commit"

3. **Hard refresh browser:**
   - Press: `Ctrl + Shift + R` (Windows/Linux)
   - Press: `Cmd + Shift + R` (Mac)

### **If user quota still 0 after Step 2:**

1. **Check script output:**
   - Should show: "✅ Fixed! Quotas updated"
   - If not: Run script again

2. **Manually check database:**
   ```bash
   # On Render Shell:
   python << 'EOF'
   from app.core.database import SessionLocal
   from app.models.user import User
   db = SessionLocal()
   user = db.query(User).filter(User.email == "asiphe.pamana@sics.co.za").first()
   if user.user_organizations:
       org = user.user_organizations[0].organization
       print(f"Organization: {org.name}")
       print(f"Package ID: {org.package_id}")
       print(f"Lead Limit: {org.lead_generation_limit}")
   db.close()
   EOF
   ```

   Expected output:
   ```
   Organization: [Org Name]
   Package ID: 1
   Lead Limit: 500
   ```

---

## ⚡ **QUICK REFERENCE:**

**Frontend Env Variable:**
```
BEFORE: https://oyi-backend-v2r6.onrender.com/api/v1
AFTER:  https://oyi-backend-v2r6.onrender.com
```

**Backend Fix Script:**
```bash
python fix_subscription_issue.py
```

**Test URLs:**
```
Super Admin: https://oyi-frontend-v2r6.onrender.com/super-admin/packages
Lead Gen:    https://oyi-frontend-v2r6.onrender.com/lead-generation
```

---

## 📞 **NEED HELP?**

If issues persist after following these steps:
1. Check Render logs for errors
2. Check browser console for errors
3. Verify environment variable is correct
4. Verify deployment completed successfully

---

**Start with Step 1 (Frontend Env Variable) - This is the main issue!** 🚀

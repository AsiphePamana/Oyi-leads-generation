# 🔍 Team Invitation Debug Guide

## 🐛 Current Issue

**Error:** "An error occurred. Please try again."

**Previous Fixes Applied:**
1. ✅ Fixed permission check (organization role instead of system role)
2. ✅ Fixed hardcoded organization ID (now fetches dynamically)

**New Problem:**
The invitation is still failing, but we need to see the actual error details.

---

## 🔧 Debugging Steps Added

I've added comprehensive logging to help identify the exact issue. The console will now show:

### **On Page Load:**
```
[TeamInvite] Fetching organizations...
[TeamInvite] Organizations response status: 200
[TeamInvite] Organizations fetched: [{id: 6, name: "dd", ...}]
[TeamInvite] Using organization ID: 6
```

### **On Form Submit:**
```
[TeamInvite] Submitting invitation with data: {
  email: "sales@sics.co.za",
  first_name: "Steve",  
  last_name: "Ben",
  organization_id: 6
}
[TeamInvite] Sending request to backend...
[TeamInvite] Response status: 400 (or other code)
[TeamInvite] Response data: {detail: "...actual error..."}
[TeamInvite] API Error Response: {...full error details...}
```

---

## 📋 **Step-by-Step Debugging**

### **Step 1: Open Browser Console**
1. Press **F12** to open DevTools
2. Click **Console** tab
3. Clear console (trash icon)

### **Step 2: Refresh the Page**
1. Hard refresh: **Ctrl+Shift+R** (or **Cmd+Shift+R** on Mac)
2. Watch console for organization fetch logs

**Expected:**
```
[TeamInvite] Fetching organizations...
[TeamInvite] Organizations response status: 200
[TeamInvite] Using organization ID: 6
```

**If you see errors here:**
- CORS error → Backend not running or wrong URL
- 401 error → Token expired, need to re-login
- 404 error → Organizations endpoint not found

### **Step 3: Try to Submit Invitation**
1. Fill out form:
   - Email: sales@sics.co.za
   - First Name: Steve
   - Last Name: Ben
2. Click "Send Invitation"
3. Watch console

**Expected Console Output:**
```
[TeamInvite] Submitting invitation with data: {...}
[TeamInvite] Response status: XXX
[TeamInvite] Response data: {...}
```

---

## 🎯 **Common Issues & Solutions**

### **Issue 1: Organization ID is 0 or null**

**Console Shows:**
```
[TeamInvite] Using organization ID: 0
```

**Cause:** Organization fetch failed

**Solutions:**
- Check if backend is running on port 8000
- Verify user is logged in (check token in localStorage)
- Check if user has any organizations

---

### **Issue 2: 403 Forbidden**

**Console Shows:**
```
[TeamInvite] Response status: 403
[TeamInvite] Response data: {detail: "Only organization owners and admins..."}
```

**Cause:** User's organization role is MEMBER (not OWNER/ADMIN)

**Solution:**
Check user's role in database:
```bash
python -c "from app.core.database import SessionLocal; from app.models.associations import UserOrganization; db = SessionLocal(); uo = db.query(UserOrganization).filter_by(user_id=7).first(); print(uo.role)"
```

---

### **Issue 3: 400 Bad Request - Team Limit Reached**

**Console Shows:**
```
[TeamInvite] Response status: 400
[TeamInvite] Response data: {detail: "Team member limit reached..."}
```

**Cause:** Organization at team member limit

**Solution:**
- Check package limits
- Delete inactive members
- Upgrade package

---

### **Issue 4: CORS Error**

**Console Shows:**
```
Access to fetch at 'http://localhost:8000/...' from origin 'http://localhost:3000' has been blocked by CORS policy
```

**Cause:** Backend not running or CORS not configured

**Solutions:**
1. Verify backend is running:
   ```bash
   lsof -i:8000
   ```
2. Restart backend if needed:
   ```bash
   bash start-all.sh
   ```

---

### **Issue 5: Network Error**

**Console Shows:**
```
[TeamInvite] Error fetching organization: TypeError: Failed to fetch
```

**Cause:** Backend not accessible

**Solutions:**
- Check backend is running
- Check firewall settings
- Verify URL is http://localhost:8000

---

## 📊 **Database Verification**

Run this to verify user's permissions:

```bash
cd /path/to/project
source venv/bin/activate
python -c "
from app.core.database import SessionLocal
from app.models.user import User
from app.models.associations import UserOrganization, OrganizationRole
from app.models.organization import Organization
from app.models.package import Package
from sqlalchemy import func

db = SessionLocal()

# Get user
user = db.query(User).filter(User.email == 'billy@sics.co.za').first()
print(f'User ID: {user.id}')
print(f'Email: {user.email}')

# Get organization membership
user_org = db.query(UserOrganization).filter(
    UserOrganization.user_id == user.id,
    UserOrganization.is_active == True
).first()

if user_org:
    print(f'\nOrganization ID: {user_org.organization_id}')
    print(f'Organization Role: {user_org.role}')
    print(f'Can Invite: {user_org.role in [OrganizationRole.OWNER, OrganizationRole.ADMIN]}')
    
    org = db.query(Organization).filter(Organization.id == user_org.organization_id).first()
    print(f'Organization Name: {org.name}')
    print(f'Package ID: {org.package_id}')
    
    if org.package_id:
        pkg = db.query(Package).filter(Package.id == org.package_id).first()
        print(f'Package: {pkg.display_name}')
        print(f'Team Limit: {pkg.team_members_limit}')
        
        count = db.query(func.count(UserOrganization.id)).filter(
            UserOrganization.organization_id == org.id,
            UserOrganization.is_active == True
        ).scalar()
        print(f'Current Members: {count}/{pkg.team_members_limit}')
        print(f'Can Add More: {count < pkg.team_members_limit}')
"
```

---

## 🎯 **What to Look For**

### **In Browser Console:**
1. ✅ Organization ID fetched correctly (not 0 or null)
2. ✅ Form data includes correct organization_id
3. ❌ **Actual error message from backend**
4. ❌ HTTP status code (400, 403, 500, etc.)

### **Share This Information:**
When you see the error, copy from console:
- `[TeamInvite] Response status: XXX`
- `[TeamInvite] Response data: {...}`

This will tell us exactly what's failing!

---

## 🚀 **Next Steps**

1. **Refresh browser** (Ctrl+Shift+R)
2. **Open console** (F12)
3. **Try to invite** someone
4. **Check console logs**
5. **Share the exact error** from:
   ```
   [TeamInvite] Response status: XXX
   [TeamInvite] Response data: {...}
   ```

---

## 💡 **Quick Fixes**

### **If backend not running:**
```bash
cd /home/asiphepamana/Documents/Development/Oyi\ Lead\ Generation/Oyi-backend/Oyi-leads-generation
bash start-all.sh
```

### **If token expired:**
1. Logout
2. Login again
3. Try invitation again

### **If organization not found:**
1. Go to Organizations page
2. Create or join an organization
3. Try invitation again

---

**The logging will show us EXACTLY what's failing. Please check the browser console and share the error messages!** 🔍

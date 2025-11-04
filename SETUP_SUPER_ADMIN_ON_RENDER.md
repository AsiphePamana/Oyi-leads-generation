# 🔧 Setup Super Admin on Render Production

This guide will help you set up `asiphe.pamana@sics.co.za` as a super admin on the production database.

---

## 📋 **Option 1: Run Script via Render Shell (Recommended)**

### **Step 1: Access Render Shell**

1. Go to https://dashboard.render.com
2. Select your backend service: `oyi-backend-v2r6`
3. Click on **"Shell"** tab in the top menu
4. Wait for shell to connect

### **Step 2: Run the Setup Script**

In the Render shell, run:

```bash
python setup_super_admin.py
```

### **Step 3: Verify Output**

You should see:

```
======================================================================
  SETTING UP SUPER ADMIN
======================================================================

Email: asiphe.pamana@sics.co.za

✅ User found (ID: X)
   Current role: member

✅ UPDATED TO SUPER ADMIN!
   Email: asiphe.pamana@sics.co.za
   Role: super_admin
   Is Active: True
   Email Verified: True
   Password: Updated

======================================================================
  VERIFICATION
======================================================================

✅ SUCCESS! Super admin is set up correctly!

📋 Login Credentials:
   Email: asiphe.pamana@sics.co.za
   Password: Oyintando@33

🌐 Production URL:
   https://oyi-frontend-v2r6.onrender.com/login

✅ After login, user will be redirected to:
   https://oyi-frontend-v2r6.onrender.com/super-admin
```

---

## 📋 **Option 2: Run via Python Console**

If the script file is not available on Render, use the Python console:

### **In Render Shell:**

```bash
python << 'EOF'
from app.core.database import SessionLocal
from app.models.user import User, UserRole
from app.core.security import get_password_hash

db = SessionLocal()

# Find user
user = db.query(User).filter(User.email == "asiphe.pamana@sics.co.za").first()

if user:
    # Update to super admin
    user.role = UserRole.SUPER_ADMIN
    user.password_hash = get_password_hash("Oyintando@33")
    user.is_active = True
    user.is_email_verified = True
    db.commit()
    print(f"✅ {user.email} is now SUPER_ADMIN")
else:
    # Create new super admin
    new_user = User(
        email="asiphe.pamana@sics.co.za",
        password_hash=get_password_hash("Oyintando@33"),
        first_name="Asiphe",
        last_name="Pamana",
        company_name="SICS Digital Agency",
        role=UserRole.SUPER_ADMIN,
        is_active=True,
        is_email_verified=True
    )
    db.add(new_user)
    db.commit()
    print(f"✅ Created super admin: {new_user.email}")

db.close()
EOF
```

---

## 📋 **Option 3: Add to Startup Script**

To automatically create the super admin on every deployment:

### **Edit `app/main.py`:**

Add this to the startup event:

```python
@app.on_event("startup")
async def startup_event():
    """Run startup tasks"""
    logger.info("Running startup tasks...")
    
    # Existing package seeding code...
    seed_packages()
    
    # Add super admin setup
    setup_super_admin()
    
    logger.info("Startup tasks completed")

def setup_super_admin():
    """Ensure super admin exists"""
    from app.core.database import SessionLocal
    from app.models.user import User, UserRole
    from app.core.security import get_password_hash
    
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.email == "asiphe.pamana@sics.co.za").first()
        
        if not user:
            # Create super admin
            user = User(
                email="asiphe.pamana@sics.co.za",
                password_hash=get_password_hash("Oyintando@33"),
                first_name="Asiphe",
                last_name="Pamana",
                company_name="SICS Digital Agency",
                role=UserRole.SUPER_ADMIN,
                is_active=True,
                is_email_verified=True
            )
            db.add(user)
            db.commit()
            logger.info("✅ Super admin created")
        elif user.role != UserRole.SUPER_ADMIN:
            # Update to super admin
            user.role = UserRole.SUPER_ADMIN
            user.is_active = True
            user.is_email_verified = True
            db.commit()
            logger.info("✅ User promoted to super admin")
        else:
            logger.info("✅ Super admin already exists")
    except Exception as e:
        logger.error(f"Error setting up super admin: {e}")
        db.rollback()
    finally:
        db.close()
```

---

## 🧪 **Verify Setup**

After running the script, test the login:

### **1. Test API Endpoint:**

```bash
# Login
curl -X POST "https://oyi-backend-v2r6.onrender.com/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "asiphe.pamana@sics.co.za",
    "password": "Oyintando@33"
  }'

# Should return:
{
  "access_token": "...",
  "token_type": "bearer"
}
```

### **2. Test /me Endpoint:**

```bash
# Get user info (use token from above)
curl -X GET "https://oyi-backend-v2r6.onrender.com/api/v1/auth/me" \
  -H "Authorization: Bearer YOUR_TOKEN"

# Should return:
{
  "email": "asiphe.pamana@sics.co.za",
  "role": "super_admin",
  "is_superuser": true,  ← Must be true!
  ...
}
```

### **3. Test in Browser:**

1. Go to: https://oyi-frontend-v2r6.onrender.com/login
2. Login with:
   - Email: `asiphe.pamana@sics.co.za`
   - Password: `Oyintando@33`
3. **Expected:** Redirect to `/super-admin` dashboard ✅
4. **Should NOT:** Go to `/packages` page ❌

---

## ⚠️ **Troubleshooting**

### **Issue: User not found**

If the user doesn't exist, the script will create it automatically.

### **Issue: Still redirects to /packages**

1. **Check backend response:**
   - Open browser DevTools (F12)
   - Go to Network tab
   - Login and check `/api/v1/auth/me` response
   - Verify `is_superuser: true`

2. **Check frontend code:**
   - Make sure frontend changes are deployed
   - Clear browser cache
   - Try incognito mode

3. **Check backend logs:**
   - Go to Render dashboard
   - Check logs for any errors
   - Look for `/api/v1/auth/me` requests

### **Issue: 500 Error on /me endpoint**

This means the `UserRole` import fix is not deployed:

1. Make sure `app/api/v1/auth.py` has:
   ```python
   from app.models.user import User, UserRole  # Line 14
   ```

2. Redeploy backend:
   ```bash
   git add app/api/v1/auth.py
   git commit -m "Fix: Add UserRole import"
   git push origin main
   ```

---

## 📊 **Deployment Checklist**

Before testing in production:

- [ ] Backend changes deployed (UserRole import fix)
- [ ] Frontend changes deployed (role-based redirect)
- [ ] Super admin script run on production database
- [ ] User `asiphe.pamana@sics.co.za` has role `super_admin`
- [ ] User is active and email verified
- [ ] Password is set to `Oyintando@33`
- [ ] `/api/v1/auth/me` returns `is_superuser: true`
- [ ] Frontend redirects to `/super-admin` after login

---

## 🎉 **Success Criteria**

When everything is working:

1. ✅ Login with `asiphe.pamana@sics.co.za`
2. ✅ Redirected to `/super-admin` dashboard
3. ✅ Can see super admin menu
4. ✅ Can access package management
5. ✅ Can approve/decline package requests
6. ✅ No package selection required

---

## 📞 **Need Help?**

If you encounter issues:

1. Check Render logs for errors
2. Verify database user role
3. Check browser console for frontend errors
4. Verify all code changes are deployed

---

**Created:** November 4, 2025  
**For:** Production deployment on Render  
**User:** asiphe.pamana@sics.co.za  
**Role:** SUPER_ADMIN

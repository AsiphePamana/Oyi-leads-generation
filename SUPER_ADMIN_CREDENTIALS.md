# 👑 SUPER ADMIN CREDENTIALS

**Date:** October 16, 2025  
**Status:** ✅ **CONFIGURED**

---

## 🔐 Super Admin Users

### **1. Asiphe Pamana**
```
Email: asiphe.pamana@sics.co.za
Temporary Password: ChangeMe123!
Role: SUPER_ADMIN
```

### **2. Lawrence**
```
Email: lawrence@sics.co.za
Temporary Password: ChangeMe123!
Role: SUPER_ADMIN
```

---

## ⚠️ IMPORTANT SECURITY NOTES

1. **Change Password Immediately**
   - These are temporary passwords
   - Change them after first login
   - Use strong, unique passwords

2. **Super Admin Privileges**
   - Full access to all features
   - Can manage packages and quotas
   - Can assign packages to organizations
   - Can view API usage statistics
   - Can manage trial periods

---

## 🚀 HOW TO LOGIN

### **Step 1: Login via API**
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "asiphe.pamana@sics.co.za",
    "password": "ChangeMe123!"
  }'
```

**Response:**
```json
{
  "access_token": "eyJhbGc...",
  "token_type": "bearer",
  "user": {
    "email": "asiphe.pamana@sics.co.za",
    "role": "super_admin"
  }
}
```

### **Step 2: Save Token**
```bash
export TOKEN="your_access_token_here"
```

### **Step 3: Test Super Admin Access**
```bash
# List packages
curl http://localhost:8000/api/v1/super-admin/packages \
  -H "Authorization: Bearer $TOKEN"

# Get API usage stats
curl http://localhost:8000/api/v1/super-admin/usage/stats \
  -H "Authorization: Bearer $TOKEN"

# Get trial statistics
curl http://localhost:8000/api/v1/super-admin/trials/stats \
  -H "Authorization: Bearer $TOKEN"
```

---

## 📊 SUPER ADMIN CAPABILITIES

### **Package Management:**
- ✅ Create custom packages
- ✅ Set trial durations (7, 14, 30 days, etc.)
- ✅ Define platform access per package
- ✅ Assign packages to organizations
- ✅ Update package settings
- ✅ Delete packages

### **API Usage Monitoring:**
- ✅ Initialize API quotas
- ✅ View real-time usage statistics
- ✅ Get usage notifications (90% threshold)
- ✅ Update quota limits
- ✅ Mark notifications as read

### **Trial Management:**
- ✅ View expiring trials
- ✅ Extend trial periods
- ✅ Check trial status for organizations
- ✅ Run expiration checks
- ✅ View trial statistics

### **User Management:**
- ✅ View all users
- ✅ Manage user roles
- ✅ View user statistics
- ✅ Access all organizations

---

## 🔧 INITIAL SETUP TASKS

### **1. Initialize API Quotas**
```bash
curl -X POST http://localhost:8000/api/v1/super-admin/usage/initialize \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "apify_google_maps_key": "apify_api_KIfd4A8loSipVn1HzSdoxX2kvvbBeE1dwNMs",
    "apify_linkedin_key": "apify_api_Fl2xykN6g4hfIZCU8d45zYhUuItVGY2bw5VQ",
    "apify_facebook_key": "apify_api_hWnOmE4VOMbirPtBRVKRa1dDoViLJj28eSrV",
    "hunter_io_key": "5837db976b65b1a00e2336256fa181afa25069ef",
    "apify_google_maps_limit": 100.0,
    "apify_linkedin_limit": 100.0,
    "apify_facebook_limit": 100.0,
    "hunter_io_limit": 500.0
  }'
```

### **2. Verify Packages**
```bash
curl http://localhost:8000/api/v1/super-admin/packages \
  -H "Authorization: Bearer $TOKEN"
```

Should return 4 default packages:
- Free Trial (14 days)
- Basic ($49/month)
- Pro ($99/month)
- Enterprise ($299/month)

### **3. Assign Package to Organization**
```bash
curl -X POST http://localhost:8000/api/v1/super-admin/packages/assign \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "organization_id": 1,
    "package_id": 1
  }'
```

---

## 🌐 ACCESS POINTS

- **API Documentation:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc
- **Health Check:** http://localhost:8000/health

---

## 🔄 CHANGE PASSWORD

### **Via API:**
```bash
curl -X PUT http://localhost:8000/api/v1/users/me/password \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "current_password": "ChangeMe123!",
    "new_password": "YourNewSecurePassword123!"
  }'
```

---

## 📞 SUPPORT

If you need to:
- Reset password
- Add more Super Admins
- Remove Super Admin access

Run: `python setup_super_admins.py`

---

**Status:** 🟢 **READY FOR USE**

**Both Super Admin accounts are active and ready to manage the platform!** 🎉

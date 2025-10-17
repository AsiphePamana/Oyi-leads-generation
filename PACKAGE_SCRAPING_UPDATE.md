# 📦 PACKAGE SCRAPING PERMISSIONS UPDATE
**Date:** October 17, 2025  
**Status:** ✅ Implemented

---

## 🎯 REQUIREMENTS IMPLEMENTED

### **New Scraping Platform Access:**

1. **Free Trial Package:**
   - ✅ Google Maps scraping **ENABLED**
   - ❌ LinkedIn scraping (disabled)
   - ❌ Facebook scraping (disabled)
   - Lead limit: 100 (adjustable by Super Admin)

2. **Basic Package:**
   - ✅ Google Maps scraping **ENABLED**
   - ✅ Facebook scraping **ENABLED**
   - ❌ LinkedIn scraping (disabled)
   - Lead limit: 1,000 (adjustable by Super Admin)

3. **Pro Package:**
   - ✅ Google Maps scraping (enabled)
   - ✅ LinkedIn scraping (enabled)
   - ❌ Facebook scraping (disabled)
   - Lead limit: 5,000 (adjustable by Super Admin)

4. **Enterprise Package:**
   - ✅ Google Maps scraping (enabled)
   - ✅ LinkedIn scraping (enabled)
   - ✅ Facebook scraping (enabled)
   - Lead limit: 50,000 (adjustable by Super Admin)

---

## 📊 BEFORE & AFTER COMPARISON

### **Free Trial Package:**
| Feature | Before | After |
|---------|--------|-------|
| Google Maps | ❌ Disabled | ✅ **ENABLED** |
| Facebook | ❌ Disabled | ❌ Disabled |
| LinkedIn | ❌ Disabled | ❌ Disabled |
| Lead Limit | 100 | 100 (adjustable) |

### **Basic Package:**
| Feature | Before | After |
|---------|--------|-------|
| Google Maps | ✅ Enabled | ✅ Enabled |
| Facebook | ❌ Disabled | ✅ **ENABLED** |
| LinkedIn | ❌ Disabled | ❌ Disabled |
| Lead Limit | 1,000 | 1,000 (adjustable) |

---

## 🔧 CHANGES MADE

### **1. Backend Package Configuration**

**File:** `app/api/v1/packages.py`

**Free Trial Package Updated:**
```python
{
    "name": "free_trial",
    "display_name": "Free Trial",
    "description": "14-day free trial with Google Maps scraping",  # Updated
    "allow_google_maps": True,  # ✅ Changed from False to True
    "allow_linkedin": False,
    "allow_facebook": False,
    "lead_generation_limit": 100,  # Super Admin can adjust
}
```

**Basic Package Updated:**
```python
{
    "name": "basic",
    "display_name": "Basic",
    "description": "Perfect for small businesses with Google Maps & Facebook scraping",  # Updated
    "allow_google_maps": True,  # Already enabled
    "allow_linkedin": False,
    "allow_facebook": True,  # ✅ Changed from False to True
    "lead_generation_limit": 1000,  # Super Admin can adjust
}
```

---

## 🔄 DATABASE UPDATE REQUIRED

### **Option 1: Run Update Script (Recommended)**

```bash
# Make script executable
chmod +x update_package_permissions.py

# Run the update script
python3 update_package_permissions.py
```

**What it does:**
- Updates existing Free Trial package to enable Google Maps
- Updates existing Basic package to enable Facebook
- Shows before/after comparison
- Displays all package configurations

### **Option 2: Manual Database Update**

```sql
-- Update Free Trial package
UPDATE packages 
SET 
    allow_google_maps = true,
    description = '14-day free trial with Google Maps scraping'
WHERE name = 'free_trial';

-- Update Basic package
UPDATE packages 
SET 
    allow_facebook = true,
    description = 'Perfect for small businesses with Google Maps & Facebook scraping'
WHERE name = 'basic';
```

### **Option 3: Re-seed Packages (If no users exist)**

```bash
# Via API (Super Admin only)
curl -X POST http://localhost:8000/api/v1/packages/seed \
  -H "Authorization: Bearer YOUR_SUPER_ADMIN_TOKEN"
```

---

## 👨‍💼 SUPER ADMIN CONTROLS

### **Adjusting Lead Limits**

Super Admin can adjust lead generation limits for any package via the API:

**Endpoint:** `PUT /api/v1/packages/{package_id}`

**Example Request:**
```bash
curl -X PUT http://localhost:8000/api/v1/packages/1 \
  -H "Authorization: Bearer SUPER_ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "lead_generation_limit": 500,
    "email_sending_limit": 1000
  }'
```

**Via Super Admin Dashboard:**
1. Navigate to `/super-admin/packages`
2. Click "Edit" on any package
3. Adjust "Lead Generation Limit"
4. Click "Save Changes"

---

## 📋 PACKAGE COMPARISON TABLE

| Package | Price/Month | Google Maps | LinkedIn | Facebook | Lead Limit | Email Limit |
|---------|-------------|-------------|----------|----------|------------|-------------|
| **Free Trial** | $0 | ✅ | ❌ | ❌ | 100* | 100 |
| **Basic** | $49 | ✅ | ❌ | ✅ | 1,000* | 2,000 |
| **Pro** | $99 | ✅ | ✅ | ❌ | 5,000* | 10,000 |
| **Enterprise** | $299 | ✅ | ✅ | ✅ | 50,000* | 100,000 |

*\* Adjustable by Super Admin*

---

## 🎨 USER-FACING CHANGES

### **Lead Generation Page**

Users will now see:

**Free Trial Users:**
```
Available Platforms:
✅ Google Maps - Find local businesses
❌ LinkedIn - Upgrade to Pro
❌ Facebook - Upgrade to Basic
```

**Basic Users:**
```
Available Platforms:
✅ Google Maps - Find local businesses
✅ Facebook - Find businesses and pages
❌ LinkedIn - Upgrade to Pro
```

**Pro Users:**
```
Available Platforms:
✅ Google Maps - Find local businesses
✅ LinkedIn - Find professionals and companies
❌ Facebook - Upgrade to Enterprise
```

**Enterprise Users:**
```
Available Platforms:
✅ Google Maps - Find local businesses
✅ LinkedIn - Find professionals and companies
✅ Facebook - Find businesses and pages
```

---

## 🔒 QUOTA ENFORCEMENT

### **How It Works:**

1. **Package Check:**
   - System checks user's organization package
   - Verifies platform access permissions
   - Displays available/unavailable platforms

2. **Lead Limit Check:**
   - Before scraping, checks current usage
   - Compares against package limit
   - Blocks scraping if limit exceeded

3. **Super Admin Override:**
   - Can adjust limits at any time
   - Changes apply immediately
   - No code deployment needed

### **Example Quota Check:**
```python
# Backend automatically checks
if organization.lead_generation_used >= organization.lead_generation_limit:
    raise HTTPException(
        status_code=403,
        detail=f"Lead generation quota exceeded. Used: {used}, Limit: {limit}"
    )
```

---

## 🧪 TESTING CHECKLIST

### **Free Trial Package:**
- [ ] Google Maps scraping works
- [ ] Facebook scraping is blocked with upgrade prompt
- [ ] LinkedIn scraping is blocked with upgrade prompt
- [ ] Lead limit enforced at 100 (or Super Admin adjusted value)
- [ ] Upgrade prompts show correct target package

### **Basic Package:**
- [ ] Google Maps scraping works
- [ ] Facebook scraping works
- [ ] LinkedIn scraping is blocked with upgrade prompt
- [ ] Lead limit enforced at 1,000 (or Super Admin adjusted value)
- [ ] Upgrade prompts show "Upgrade to Pro" for LinkedIn

### **Super Admin Controls:**
- [ ] Can view all packages
- [ ] Can edit lead limits
- [ ] Can edit email limits
- [ ] Can enable/disable platforms
- [ ] Changes reflect immediately

### **Quota Enforcement:**
- [ ] Scraping blocked when limit reached
- [ ] Clear error message shown
- [ ] Quota resets monthly (if implemented)
- [ ] Usage tracked accurately

---

## 📝 API ENDPOINTS AFFECTED

### **1. Get Platforms**
`GET /api/v1/lead-generation/platforms`

**Response includes platform availability:**
```json
{
  "platforms": [
    {
      "id": "google_maps",
      "name": "Google Maps Scraping",
      "available": true,
      "requires_upgrade": false
    },
    {
      "id": "facebook",
      "name": "Facebook Scraping",
      "available": true,  // Now true for Basic+
      "requires_upgrade": false
    }
  ],
  "current_package": {
    "name": "basic",
    "scraping_enabled": true
  }
}
```

### **2. Scrape Endpoint**
`POST /api/v1/scraping/google-places`
`POST /api/v1/scraping/facebook`

**Validates:**
- Package has platform access
- Lead quota not exceeded
- Organization is active

---

## 🚀 DEPLOYMENT STEPS

### **Step 1: Update Code**
```bash
# Pull latest changes
git pull origin main

# Code is already updated in packages.py
```

### **Step 2: Update Database**
```bash
# Run update script
python3 update_package_permissions.py

# Or manually update via SQL
```

### **Step 3: Restart Backend**
```bash
# Restart FastAPI server
./START_SERVICES.sh
# Or
uvicorn app.main:app --reload
```

### **Step 4: Verify Changes**
```bash
# Check packages
curl http://localhost:8000/api/v1/packages \
  -H "Authorization: Bearer TOKEN"

# Check platforms (as Free Trial user)
curl http://localhost:8000/api/v1/lead-generation/platforms \
  -H "Authorization: Bearer FREE_TRIAL_TOKEN"
```

### **Step 5: Test Scraping**
1. Login as Free Trial user
2. Go to Lead Generation page
3. Verify Google Maps is available
4. Try scraping - should work
5. Verify Facebook shows upgrade prompt

---

## 💡 SUPER ADMIN GUIDE

### **Adjusting Lead Limits:**

**Scenario 1: Increase Free Trial Limit**
```
1. Go to Super Admin Dashboard
2. Click "Packages"
3. Find "Free Trial" package
4. Click "Edit"
5. Change "Lead Generation Limit" from 100 to 200
6. Click "Save"
7. Users immediately get new limit
```

**Scenario 2: Custom Package for VIP Client**
```
1. Create new package or edit existing
2. Set custom lead limit (e.g., 10,000)
3. Enable desired platforms
4. Assign to client's organization
5. Client gets custom limits
```

**Scenario 3: Temporary Limit Increase**
```
1. Edit organization directly (not package)
2. Increase organization's lead_generation_limit
3. This overrides package default
4. Reset to package default later if needed
```

---

## 📊 ANALYTICS & MONITORING

### **Track Usage:**
- Monitor lead generation by package
- Track which platforms are most used
- Identify users hitting limits
- Analyze upgrade patterns

### **Metrics to Watch:**
- Free Trial → Basic conversion rate
- Basic → Pro conversion rate
- Platform usage distribution
- Quota utilization percentage

---

## ❓ FAQ

### **Q: Will existing Free Trial users get Google Maps access?**
A: Yes, immediately after database update.

### **Q: Can Super Admin give Free Trial users Facebook access?**
A: Yes, by editing the Free Trial package or individual organization.

### **Q: What happens if a user exceeds their limit?**
A: Scraping is blocked with a clear error message and upgrade prompt.

### **Q: Can limits be different per organization?**
A: Yes, Super Admin can set custom limits per organization, overriding package defaults.

### **Q: Do limits reset monthly?**
A: This depends on your quota reset implementation. Typically yes.

### **Q: Can users see their quota usage?**
A: Yes, displayed on Lead Generation page and Dashboard.

---

## ✅ COMPLETION CHECKLIST

- [x] Updated Free Trial package configuration
- [x] Updated Basic package configuration
- [x] Created database update script
- [x] Documented changes
- [x] Created testing checklist
- [x] Documented Super Admin controls
- [ ] Run database update script
- [ ] Test Free Trial scraping
- [ ] Test Basic scraping
- [ ] Verify upgrade prompts
- [ ] Test Super Admin limit adjustments

---

## 🎉 SUMMARY

**What Changed:**
- ✅ Free Trial now includes Google Maps scraping
- ✅ Basic now includes Facebook scraping
- ✅ Super Admin can adjust all lead limits
- ✅ Clear upgrade paths for users

**Benefits:**
- 🎯 Better user onboarding (Free Trial has real scraping)
- 💰 Clear value proposition for Basic package
- 🔧 Flexible limit management for Super Admin
- 📈 Improved conversion funnel

**Next Steps:**
1. Run `update_package_permissions.py`
2. Test with Free Trial account
3. Test with Basic account
4. Verify Super Admin controls
5. Monitor usage and conversions

---

**Implementation Complete!** ✅  
**Ready for deployment and testing!** 🚀


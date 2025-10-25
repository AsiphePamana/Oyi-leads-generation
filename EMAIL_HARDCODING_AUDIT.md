# 📧 EMAIL HARDCODING AUDIT

**Date:** October 25, 2025  
**Focus:** Hardcoded vs Dynamic Email Addresses  
**Status:** ⚠️ ISSUES FOUND

---

## 📋 **AUDIT SUMMARY**

| Category | Should Be | Current Status | Compliance |
|----------|-----------|----------------|------------|
| System Sender Address | Hardcoded/Config | ❌ Hardcoded in code | ⚠️ **WRONG LOCATION** |
| Verification Sender | Hardcoded/Config | ❌ Hardcoded in code | ⚠️ **WRONG LOCATION** |
| Admin Recipients | Configurable | ❌ Hardcoded in code | 🔴 **FAILED** |
| Sales Contact | Configurable | ❌ Hardcoded in code | 🔴 **FAILED** |
| User Registration Emails | Dynamic (from input) | ✅ From user input | ✅ **PASSED** |
| Notification Recipients | Dynamic (from DB) | ✅ From database | ✅ **PASSED** |
| Request Recipients | Dynamic (from form) | ✅ From database | ✅ **PASSED** |

---

## ✅ **WHAT SHOULD BE HARDCODED (But in Config, Not Code)**

### **1. System Sender Address**

**Requirement:** Hardcode in environment variable/config  
**Current Implementation:** ❌ Hardcoded in source code

#### **Found:**

**File: `app/core/email.py`**
```python
Line 108: VERIFICATION_SMTP_USERNAME = "admin@sics.co.za"  ❌ WRONG!
Line 169: SYSTEM_SMTP_USERNAME = "admin@sics.co.za"      ❌ WRONG!
```

**File: `app/services/enhanced_email_service.py`**
```python
Line 94:  from_address: str = "admin@sics.co.za"         ❌ WRONG!
Line 115: SYSTEM_SMTP_USERNAME = "admin@sics.co.za"      ❌ WRONG!
```

**Should be:**
```python
# ✅ CORRECT - In config.py (already exists!)
EMAIL_FROM_ADDRESS: str = os.getenv("EMAIL_FROM_ADDRESS", "noreply@yourdomain.com")

# ✅ CORRECT - In code (use config)
from app.core.config import settings
SYSTEM_SMTP_USERNAME = settings.EMAIL_FROM_ADDRESS
```

**Impact:** 🟡 **MEDIUM** - Works but wrong location

---

### **2. Admin Notification Recipients**

**Requirement:** Configurable via environment variable or database  
**Current Implementation:** ❌ Hardcoded in source code

#### **Found:**

**File: `app/api/v1/contact.py`**
```python
Line 49: to_emails=["sales@sics.co.za"],                                    ❌ HARDCODED!
Line 50: cc_emails=["asiphe.pamana@sics.co.za", "lawrence@sics.co.za"],    ❌ HARDCODED!
```

**Should be:**
```python
# ✅ CORRECT - In .env file
ADMIN_NOTIFICATION_EMAILS=sales@sics.co.za,asiphe.pamana@sics.co.za,lawrence@sics.co.za
SALES_EMAIL=sales@sics.co.za

# ✅ CORRECT - In config.py
ADMIN_NOTIFICATION_EMAILS: List[str] = os.getenv(
    "ADMIN_NOTIFICATION_EMAILS", 
    "admin@yourdomain.com"
).split(",")
SALES_EMAIL: str = os.getenv("SALES_EMAIL", "sales@yourdomain.com")

# ✅ CORRECT - In code
to_emails = [settings.SALES_EMAIL]
cc_emails = settings.ADMIN_NOTIFICATION_EMAILS
```

**Impact:** 🔴 **HIGH** - Cannot change recipients without code change

---

### **3. Sales Contact Email (in templates)**

**Requirement:** Configurable  
**Current Implementation:** ❌ Hardcoded in templates

#### **Found:**

**File: `app/templates/package_request_emails.py`**
```python
Line 54: Contact us at <a href="mailto:sales@sics.co.za">sales@sics.co.za</a>  ❌ HARDCODED!
```

**File: `app/core/email.py`**
```python
Line 441: Email: sales@sics.co.za     ❌ HARDCODED!
```

**File: `app/services/package_request_workflow_service.py`**
```python
Line 310: Contact sales@sics.co.za for more information.   ❌ HARDCODED!
```

**File: `app/services/notification_service.py`**
```python
Line 126: contact our sales team at sales@sics.co.za    ❌ HARDCODED!
Line 177: contact our sales team at sales@sics.co.za    ❌ HARDCODED!
```

**Should be:**
```python
# ✅ CORRECT - In config
SALES_CONTACT_EMAIL: str = os.getenv("SALES_CONTACT_EMAIL", "sales@yourdomain.com")

# ✅ CORRECT - In templates
f"Contact us at {settings.SALES_CONTACT_EMAIL}"
```

**Impact:** 🟡 **MEDIUM** - Cannot rebrand without code changes

---

## ✅ **WHAT SHOULD BE DYNAMIC (From Database/Input)**

### **1. User Registration Emails** ✅

**Requirement:** From user input, validated  
**Current Implementation:** ✅ **CORRECT**

**Found:** User emails retrieved from registration form input and validated.

```python
# ✅ CORRECT - From user input
@router.post("/register")
def register(user: UserCreate, db: Session):
    email = user.email  # From form input, validated
```

**Impact:** ✅ **GOOD** - No issues

---

### **2. Notification Recipients** ✅

**Requirement:** From database based on user/request  
**Current Implementation:** ✅ **CORRECT**

**Found:** Recipients loaded from database.

```python
# ✅ CORRECT - From database
user = db.query(User).filter(User.id == request.user_id).first()
send_email(to_email=user.email)
```

**Impact:** ✅ **GOOD** - No issues

---

### **3. Request Recipients** ✅

**Requirement:** From form/session, validated  
**Current Implementation:** ✅ **CORRECT**

**Found:** Email from authenticated user session.

```python
# ✅ CORRECT - From current user
current_user: User = Depends(get_current_user)
send_email(to_email=current_user.email)
```

**Impact:** ✅ **GOOD** - No issues

---

### **4. Password Reset Recipients** ✅

**Requirement:** From database (user requesting reset)  
**Current Implementation:** ✅ **CORRECT**

**Found:** Retrieved from database based on email input.

```python
# ✅ CORRECT - From database lookup
user = db.query(User).filter(User.email == email).first()
if user:
    send_password_reset_email(email=user.email, token=token)
```

**Impact:** ✅ **GOOD** - No issues

---

## 🔧 **REQUIRED FIXES**

### **Priority 1: HIGH - Make Configurable**

#### **Fix 1: Move System Sender to Config**

**Files to update:**
- `app/core/email.py` (2 locations)
- `app/services/enhanced_email_service.py` (2 locations)

**Current:**
```python
# ❌ WRONG
SYSTEM_SMTP_USERNAME = "admin@sics.co.za"
SYSTEM_SMTP_PASSWORD = "Oyintando@33"
```

**Should be:**
```python
# ✅ CORRECT
from app.core.config import settings

SYSTEM_SMTP_USERNAME = settings.EMAIL_FROM_ADDRESS
SYSTEM_SMTP_PASSWORD = os.getenv("SYSTEM_SMTP_PASSWORD", "")
```

---

#### **Fix 2: Move Admin Recipients to Config**

**File to update:** `app/api/v1/contact.py`

**Current:**
```python
# ❌ WRONG
to_emails=["sales@sics.co.za"]
cc_emails=["asiphe.pamana@sics.co.za", "lawrence@sics.co.za"]
```

**Should be:**
```python
# ✅ CORRECT
to_emails=[settings.SALES_EMAIL]
cc_emails=settings.ADMIN_NOTIFICATION_EMAILS
```

**Add to config.py:**
```python
SALES_EMAIL: str = os.getenv("SALES_EMAIL", "sales@yourdomain.com")
ADMIN_NOTIFICATION_EMAILS: List[str] = os.getenv(
    "ADMIN_NOTIFICATION_EMAILS", 
    "admin@yourdomain.com"
).split(",")
```

**Add to .env:**
```bash
SALES_EMAIL=sales@sics.co.za
ADMIN_NOTIFICATION_EMAILS=asiphe.pamana@sics.co.za,lawrence@sics.co.za
```

---

#### **Fix 3: Move Sales Contact to Config**

**Files to update:**
- `app/templates/package_request_emails.py`
- `app/core/email.py`
- `app/services/package_request_workflow_service.py`
- `app/services/notification_service.py`

**Current:**
```python
# ❌ WRONG
body += "Contact sales@sics.co.za for more information."
```

**Should be:**
```python
# ✅ CORRECT
from app.core.config import settings
body += f"Contact {settings.SALES_CONTACT_EMAIL} for more information."
```

**Add to config.py:**
```python
SALES_CONTACT_EMAIL: str = os.getenv("SALES_CONTACT_EMAIL", "sales@yourdomain.com")
SUPPORT_EMAIL: str = os.getenv("SUPPORT_EMAIL", "support@yourdomain.com")
```

---

### **Priority 2: MEDIUM - Add Missing Config**

#### **Fix 4: Add Email Configuration to .env.example**

**Add to `.env.example`:**
```bash
# ============================================
# SYSTEM EMAIL CONFIGURATION
# ============================================

# System Sender (for all outbound emails)
EMAIL_FROM_ADDRESS=noreply@yourdomain.com
EMAIL_FROM_NAME=Your System Name
EMAIL_REPLY_TO=support@yourdomain.com

# System SMTP Credentials
SYSTEM_SMTP_HOST=smtp.gmail.com
SYSTEM_SMTP_PORT=587
SYSTEM_SMTP_USERNAME=your-system-email@gmail.com
SYSTEM_SMTP_PASSWORD=your-app-password

# Contact Emails (displayed to users)
SALES_CONTACT_EMAIL=sales@yourdomain.com
SUPPORT_EMAIL=support@yourdomain.com

# Admin Notifications (comma-separated)
ADMIN_NOTIFICATION_EMAILS=admin1@yourdomain.com,admin2@yourdomain.com
```

---

## 📊 **COMPLIANCE CHECKLIST**

### **Your Requirements vs Current Implementation:**

| Requirement | Expected | Current | Status |
|-------------|----------|---------|--------|
| **SHOULD BE HARDCODED (in config):** |
| System sender address | Env variable | ❌ In code | 🔴 **FIX NEEDED** |
| Verification sender | Env variable | ❌ In code | 🔴 **FIX NEEDED** |
| Admin recipients | Env variable/DB | ❌ In code | 🔴 **FIX NEEDED** |
| Sales contact | Env variable | ❌ In code | 🔴 **FIX NEEDED** |
| **SHOULD BE DYNAMIC:** |
| User registration emails | From input | ✅ From input | ✅ **CORRECT** |
| Request recipients | From form/session | ✅ From session | ✅ **CORRECT** |
| Notification recipients | From database | ✅ From DB | ✅ **CORRECT** |
| Password reset emails | From database | ✅ From DB | ✅ **CORRECT** |

---

## 🎯 **SUMMARY**

### **✅ What's Working:**
- ✅ User emails are dynamic (from input/database)
- ✅ No user-specific emails are hardcoded
- ✅ Recipient emails retrieved from database
- ✅ Proper validation of user input

### **❌ What Needs Fixing:**
- ❌ System sender email hardcoded in code (should be in .env)
- ❌ Admin recipients hardcoded in code (should be in .env)
- ❌ Sales contact email hardcoded in templates (should be in .env)
- ❌ SMTP credentials hardcoded (should be in .env)

### **Impact:**
- 🟡 **Rebranding Difficulty:** Cannot change company emails without code changes
- 🟡 **Deployment Issues:** Cannot configure different emails per environment
- 🟡 **Maintenance:** Hard to manage multiple environments (dev/staging/prod)

---

## 🚀 **RECOMMENDED ACTION PLAN**

### **Phase 1: Configuration (1-2 hours)**
1. ✅ Add email configuration to `config.py`
2. ✅ Add email settings to `.env.example`
3. ✅ Update `.env` with actual values

### **Phase 2: Code Updates (2-3 hours)**
1. ✅ Replace hardcoded system emails with `settings.EMAIL_FROM_ADDRESS`
2. ✅ Replace hardcoded admin emails with `settings.ADMIN_NOTIFICATION_EMAILS`
3. ✅ Replace hardcoded sales emails with `settings.SALES_CONTACT_EMAIL`
4. ✅ Replace hardcoded SMTP credentials with environment variables

### **Phase 3: Testing (1 hour)**
1. ✅ Test email sending with new configuration
2. ✅ Verify all emails use correct sender
3. ✅ Verify admin notifications go to configured recipients
4. ✅ Test in different environments

---

## 📝 **IMPLEMENTATION READY**

All fixes identified and ready to implement:

- [ ] **Fix 1:** Move system sender to environment variables
- [ ] **Fix 2:** Move admin recipients to environment variables
- [ ] **Fix 3:** Move sales contact to environment variables
- [ ] **Fix 4:** Move SMTP credentials to environment variables
- [ ] **Fix 5:** Add email configuration documentation

**Estimated Time:** 3-4 hours total

---

## ⏸️ **AWAITING YOUR APPROVAL**

Please review this audit and confirm:

1. **Do you approve moving hardcoded emails to environment variables?**
2. **Should I implement all fixes now?**
3. **Any specific email addresses you want configured?**

Once approved, I will:
1. Update `config.py` with email settings
2. Update all hardcoded emails to use config
3. Add comprehensive `.env.example` documentation
4. Test all email functionality

---

**Ready to implement when you approve.** 📧

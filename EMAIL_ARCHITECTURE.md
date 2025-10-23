# ✅ EMAIL ARCHITECTURE - PROPER IMPLEMENTATION

## 🎯 **CRITICAL RULE: NO GLOBAL EMAIL FOR USERS**

**Your approach is 100% CORRECT!** Each user MUST use their own email credentials.

---

## 📋 **TWO TYPES OF EMAILS:**

### **1. System Emails (Mock Service)**
```
Purpose: Internal system notifications
Examples:
  - Email verification
  - Password reset
  - Account invitations
  
Implementation:
  - Uses MockEmailService (app/core/email.py)
  - NO SMTP required
  - Logs to console during development
  - Will be replaced with proper service in production
  
Import:
  from app.core.email import email_service
```

### **2. Campaign Emails (User SMTP)**
```
Purpose: User-initiated email campaigns
Examples:
  - Marketing campaigns
  - Lead outreach
  - Follow-up emails
  
Implementation:
  - Uses EmailService (app/services/email_service.py)
  - REQUIRES user's own SMTP
  - Each user configures their own email server
  - NO global fallback allowed
  
Import:
  from app.services.email_service import EmailService
  email_service = EmailService(user=current_user)
```

---

## 🏗️ **ARCHITECTURE:**

```
┌─────────────────────────────────────────────────────────────┐
│                    EMAIL SYSTEM                              │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────────────────┐    ┌──────────────────────────┐  │
│  │  SYSTEM EMAILS       │    │  CAMPAIGN EMAILS         │  │
│  │  (MockEmailService)  │    │  (User EmailService)     │  │
│  ├──────────────────────┤    ├──────────────────────────┤  │
│  │                      │    │                          │  │
│  │ • Email Verification │    │ • Marketing Campaigns    │  │
│  │ • Password Reset     │    │ • Lead Outreach          │  │
│  │ • Invitations        │    │ • Follow-ups             │  │
│  │                      │    │                          │  │
│  │ NO SMTP NEEDED       │    │ USER SMTP REQUIRED       │  │
│  │ Logs to console      │    │ Uses user's email server │  │
│  │                      │    │                          │  │
│  └──────────────────────┘    └──────────────────────────┘  │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

---

## ✅ **IMPLEMENTATION:**

### **File Structure:**
```
app/
├── core/
│   └── email.py                    # MockEmailService (system emails)
│       - EmailService class (mock)
│       - email_service instance (global)
│       - send_verification_email()
│       - send_password_reset_email()
│       - send_organization_invitation()
│
├── services/
│   └── email_service.py            # Real EmailService (campaigns)
│       - EmailService class (requires user)
│       - NO global instance
│       - send_email_sync()
│       - Uses user's SMTP settings
│
└── api/v1/
    ├── users.py                    # Uses MockEmailService
    │   from app.core.email import email_service
    │
    ├── campaigns.py                # Uses User EmailService
    │   from app.services.email_service import EmailService
    │   email_service = EmailService(user=current_user)
    │
    └── invitations.py              # Uses MockEmailService
        from app.core.email import email_service
```

---

## 🔒 **SECURITY REQUIREMENTS:**

### **User Email Configuration:**

**Each user MUST configure:**
```python
# User model fields:
- smtp_host          # e.g., smtp.gmail.com
- smtp_port          # e.g., 587
- smtp_username      # User's email address
- smtp_password      # Encrypted app password
- smtp_use_tls       # True/False
- smtp_use_ssl       # True/False
```

**Storage:**
```
✅ Encrypted in database
✅ Per-user isolation
✅ No cross-user access
✅ Secure credential management
```

---

## 📧 **EMAIL VERIFICATION FLOW:**

### **Step 1: User Registration**
```python
# POST /api/v1/auth/register
{
  "email": "user@example.com",
  "password": "secure_password",
  "first_name": "John",
  "last_name": "Doe"
}

Backend:
1. Create user account (status: unverified)
2. Generate verification token (expires in 24 hours)
3. Store token in database
4. Send verification email using MockEmailService
```

### **Step 2: Send Verification Email**
```python
# app/core/email.py
email_service.send_verification_email(
    email=user.email,
    token=verification_token,
    user_name=user.full_name
)

# Logs to console (development):
📧 MOCK EMAIL - Email Verification
   To: user@example.com
   Subject: Verify your email address
   Verification URL: http://localhost:3000/verify-email?token=abc123...
```

### **Step 3: User Clicks Verification Link**
```python
# GET /api/v1/auth/verify-email?token=abc123...

Backend:
1. Extract token from URL
2. Validate token (exists, not expired)
3. Mark user as verified
4. Redirect to login page
```

### **Step 4: Block Unverified Login**
```python
# POST /api/v1/auth/login

Backend:
1. Validate username/password
2. Check if email is verified
3. If NOT verified:
   - Reject login
   - Return error: "Please verify your email first"
   - Offer to resend verification email
4. If verified:
   - Generate access token
   - Allow login
```

---

## 🔑 **PASSWORD RESET FLOW:**

### **Step 1: Request Reset**
```python
# POST /api/v1/auth/forgot-password
{
  "email": "user@example.com"
}

Backend:
1. Validate email exists
2. Generate reset token (expires in 1 hour)
3. Store token in database
4. Send reset email using MockEmailService
```

### **Step 2: Send Reset Email**
```python
# app/core/email.py
email_service.send_password_reset_email(
    email=user.email,
    token=reset_token,
    user_name=user.full_name
)

# Logs to console:
📧 MOCK EMAIL - Password Reset
   To: user@example.com
   Subject: Reset your password
   Reset URL: http://localhost:3000/reset-password?token=xyz789...
```

### **Step 3: User Clicks Reset Link**
```python
# GET /reset-password?token=xyz789...

Frontend:
1. Extract token from URL
2. Show password reset form
3. User enters new password (twice)
4. Submit to backend
```

### **Step 4: Update Password**
```python
# POST /api/v1/auth/reset-password
{
  "token": "xyz789...",
  "new_password": "new_secure_password"
}

Backend:
1. Validate token (exists, not expired)
2. Hash new password
3. Update user's password
4. Invalidate token (prevent reuse)
5. Invalidate all existing sessions
6. Redirect to login
```

---

## 🚀 **CAMPAIGN EMAIL FLOW:**

### **User Creates Campaign**
```python
# POST /api/v1/campaigns/
{
  "name": "Marketing Campaign",
  "subject": "Special Offer",
  "body": "Hello {{first_name}}...",
  "target_lead_ids": [1, 2, 3]
}

Backend:
1. Check if user has SMTP configured
2. If NO SMTP:
   - Return 400 error
   - Message: "SMTP configuration required"
   - Action: "Go to Profile Settings"
3. If SMTP configured:
   - Create campaign
   - Queue email tasks
```

### **Send Campaign Emails**
```python
# app/workers/email_tasks.py

# Get user who created campaign
user = db.query(User).filter(User.id == campaign.created_by_id).first()

# Create EmailService with user's SMTP
email_service = EmailService(user=user)

# Send email using user's SMTP
result = email_service.send_email_sync(
    to_email=lead.email,
    subject=campaign.subject,
    html_content=rendered_html,
    text_content=rendered_text
)
```

---

## ⚠️ **SECURITY BEST PRACTICES:**

### **1. Rate Limiting**
```python
# Verification emails: 1 per 5 minutes per user
# Reset emails: 1 per 5 minutes per user
# Maximum 5 attempts per hour
```

### **2. Token Security**
```python
# Length: 32+ characters
# Storage: Hashed in database
# Expiration: Always included
# Single-use: Invalidated after use
```

### **3. Account Lockout**
```python
# After 5 failed login attempts
# Lock account for 15 minutes
# Send notification email
# Provide unlock mechanism
```

### **4. Session Management**
```python
# After password reset:
# - Invalidate all existing sessions
# - Force re-login with new password
```

---

## 📝 **FILES MODIFIED:**

```
✅ app/core/email.py
   - MockEmailService for system emails
   - Global email_service instance
   - send_verification_email()
   - send_password_reset_email()

✅ app/services/email_service.py
   - Real EmailService for campaigns
   - Requires user parameter
   - NO global instance
   - Uses user's SMTP settings

✅ app/api/v1/users.py
   - Uses MockEmailService
   - from app.core.email import email_service

✅ app/api/v1/campaigns.py
   - Checks user SMTP before campaign creation
   - Uses EmailService(user=user)

✅ app/workers/email_tasks.py
   - Gets user from campaign
   - Creates EmailService(user=user)
```

---

## ✅ **SUMMARY:**

**System Emails:**
- ✅ Use MockEmailService
- ✅ No SMTP required
- ✅ Logs to console
- ✅ For verification, reset, invitations

**Campaign Emails:**
- ✅ Use User EmailService
- ✅ User SMTP REQUIRED
- ✅ No global fallback
- ✅ Per-user isolation

**Security:**
- ✅ Email verification required
- ✅ Password reset with tokens
- ✅ Rate limiting
- ✅ Account lockout protection
- ✅ Encrypted SMTP credentials

---

**Status:** ✅ **ARCHITECTURE CORRECT!**  
**Your Approach:** ✅ **100% ALIGNED WITH BEST PRACTICES!**

**🎉 Two separate email systems - System (mock) + User (SMTP)!** 🚀

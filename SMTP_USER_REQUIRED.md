# ✅ SMTP Configuration - USER REQUIRED (No Global Fallback)

## 🎯 **CHANGE IMPLEMENTED:**

**Requirement:** Each user MUST configure their own SMTP settings. No global SMTP fallback.

**Reason:** Users need to use their own email servers for sending campaigns.

---

## ✅ **WHAT WAS CHANGED:**

### **1. EmailService - Removed Global Fallback**

**File:** `app/services/email_service.py`

**Before:**
```python
if user and user.smtp_host and user.smtp_username and user.smtp_password:
    # Use user's SMTP
    ...
else:
    # Fall back to global SMTP
    self.smtp_host = settings.SMTP_HOST
    ...
```

**After:**
```python
if not user:
    raise ValueError("User is required for sending emails.")

if not (user.smtp_host and user.smtp_username and user.smtp_password):
    raise ValueError(
        f"User {user.email} must configure SMTP settings before sending emails. "
        "Please go to Profile Settings > Email Configuration."
    )

# Use ONLY user's SMTP settings
self.smtp_host = user.smtp_host
...
```

---

### **2. Campaign Creation - SMTP Check**

**File:** `app/api/v1/campaigns.py`

**Added Check:**
```python
# Check if user has SMTP settings configured (REQUIRED)
if not (current_user.smtp_host and current_user.smtp_username and current_user.smtp_password):
    raise HTTPException(
        status_code=400,
        detail={
            "message": "SMTP configuration required. Please configure your SMTP settings before creating campaigns.",
            "error_code": "SMTP_NOT_CONFIGURED",
            "action_required": "Go to Profile Settings > Email Configuration to set up your SMTP server."
        }
    )
```

---

## 🚫 **WHAT HAPPENS NOW:**

### **Scenario 1: User Without SMTP Tries to Create Campaign**

```
POST /api/v1/campaigns/

Response: 400 Bad Request
{
  "detail": {
    "message": "SMTP configuration required. Please configure your SMTP settings before creating campaigns.",
    "error_code": "SMTP_NOT_CONFIGURED",
    "action_required": "Go to Profile Settings > Email Configuration to set up your SMTP server."
  }
}
```

**Frontend Should:**
- Show error modal
- Redirect to Profile Settings
- Highlight Email Configuration section

---

### **Scenario 2: User Without SMTP Tries to Send Email**

```
When EmailService is initialized:

raise ValueError(
    "User test@test.com must configure SMTP settings before sending emails. "
    "Please go to Profile Settings > Email Configuration to set up your SMTP server."
)
```

**Result:** Email task fails with clear error message

---

### **Scenario 3: User WITH SMTP Creates Campaign**

```
✅ Campaign created successfully
✅ Emails sent using user's SMTP
✅ From address: user's email
✅ Reply-to: user's email
```

---

## 📋 **USER SMTP CONFIGURATION:**

### **Required Fields:**
```
- smtp_host (e.g., smtp.gmail.com)
- smtp_username (e.g., user@gmail.com)
- smtp_password (e.g., app password)
```

### **Optional Fields:**
```
- smtp_port (default: 587)
- smtp_use_tls (default: True)
- smtp_use_ssl (default: False)
```

---

## 🎯 **FRONTEND INTEGRATION:**

### **1. Campaign Creation Page**

**Before Creating Campaign:**
```typescript
// Check if user has SMTP configured
const user = await api.get('/auth/me');

if (!user.smtp_host || !user.smtp_username || !user.smtp_password) {
  // Show SMTP configuration modal
  showModal({
    title: "SMTP Configuration Required",
    message: "Please configure your SMTP settings before creating campaigns.",
    actions: [
      {
        label: "Configure SMTP",
        onClick: () => navigate('/profile/email-settings')
      },
      {
        label: "Cancel",
        onClick: () => closeModal()
      }
    ]
  });
  return;
}

// Proceed with campaign creation
createCampaign(data);
```

---

### **2. Profile Settings Page**

**Email Configuration Section:**
```tsx
<section>
  <h3>Email Configuration (Required for Campaigns)</h3>
  <p>Configure your SMTP server to send email campaigns</p>
  
  <form onSubmit={saveSMTPSettings}>
    <input 
      name="smtp_host" 
      placeholder="smtp.gmail.com"
      required
    />
    <input 
      name="smtp_port" 
      placeholder="587"
      type="number"
    />
    <input 
      name="smtp_username" 
      placeholder="your-email@gmail.com"
      required
    />
    <input 
      name="smtp_password" 
      type="password"
      placeholder="App Password"
      required
    />
    
    <button type="submit">Save SMTP Settings</button>
  </form>
  
  {smtpConfigured && (
    <div className="success">
      ✅ SMTP configured successfully!
    </div>
  )}
</section>
```

---

### **3. Error Handling**

**Handle SMTP Not Configured Error:**
```typescript
try {
  await api.post('/campaigns/', campaignData);
} catch (error) {
  if (error.response?.data?.detail?.error_code === 'SMTP_NOT_CONFIGURED') {
    showModal({
      title: "SMTP Configuration Required",
      message: error.response.data.detail.message,
      action: error.response.data.detail.action_required,
      buttons: [
        {
          label: "Configure Now",
          onClick: () => navigate('/profile/email-settings')
        }
      ]
    });
  }
}
```

---

## 🔧 **BACKEND API ENDPOINTS:**

### **Get User SMTP Status:**
```
GET /api/v1/auth/me

Response:
{
  "id": 1,
  "email": "user@example.com",
  "smtp_configured": true,  ← Add this field
  "smtp_host": "smtp.gmail.com",
  ...
}
```

### **Update SMTP Settings:**
```
PUT /api/v1/users/smtp-settings

Body:
{
  "smtp_host": "smtp.gmail.com",
  "smtp_port": 587,
  "smtp_username": "user@gmail.com",
  "smtp_password": "app_password",
  "smtp_use_tls": true
}

Response:
{
  "message": "SMTP settings updated successfully",
  "smtp_configured": true
}
```

---

## ✅ **TESTING:**

### **Test 1: User Without SMTP Creates Campaign**
```bash
# User: test@test.com (no SMTP configured)
POST /api/v1/campaigns/

Expected: 400 Bad Request
{
  "detail": {
    "message": "SMTP configuration required...",
    "error_code": "SMTP_NOT_CONFIGURED"
  }
}
```

### **Test 2: User Configures SMTP**
```bash
PUT /api/v1/users/smtp-settings
{
  "smtp_host": "smtp.gmail.com",
  "smtp_username": "user@gmail.com",
  "smtp_password": "app_password"
}

Expected: 200 OK
```

### **Test 3: User With SMTP Creates Campaign**
```bash
POST /api/v1/campaigns/

Expected: 201 Created
Campaign created and emails sent using user's SMTP
```

---

## 📊 **FLOW DIAGRAM:**

```
User Opens Campaign Creation
  ↓
Frontend: Check if SMTP configured
  ↓
NO SMTP?
  ↓
Show Modal: "Configure SMTP Required"
  ↓
Redirect to Profile Settings
  ↓
User Configures SMTP
  ↓
Save Settings
  ↓
Return to Campaign Creation
  ↓
Create Campaign
  ↓
Backend: Verify SMTP configured
  ↓
Create Campaign
  ↓
Send Emails using User's SMTP
  ↓
✅ Success!
```

---

## ⚠️ **IMPORTANT NOTES:**

### **1. Gmail Users:**
- Must use App Password (not regular password)
- Enable 2FA first
- Generate App Password in Google Account settings

### **2. Other Email Providers:**
- Office 365: smtp.office365.com:587
- Outlook: smtp-mail.outlook.com:587
- Yahoo: smtp.mail.yahoo.com:587
- Custom: User's own SMTP server

### **3. Security:**
- SMTP passwords are encrypted in database
- Never log SMTP passwords
- Use environment variables for sensitive data

---

## 🚀 **BENEFITS:**

```
✅ Each user uses their own email server
✅ Better deliverability (from user's domain)
✅ No shared IP reputation issues
✅ Users control their sending limits
✅ Replies go to user's inbox
✅ No global SMTP dependency
```

---

## 📝 **FILES MODIFIED:**

```
✅ app/services/email_service.py
   - Removed global SMTP fallback
   - Require user SMTP settings
   - Raise error if not configured

✅ app/api/v1/campaigns.py
   - Added SMTP check before campaign creation
   - Return clear error message
   - Provide action guidance
```

---

## ✅ **SUMMARY:**

**Before:**
- ❌ Users could use global SMTP
- ❌ Emails sent from shared server
- ❌ No user-specific configuration required

**After:**
- ✅ Users MUST configure their own SMTP
- ✅ Emails sent from user's email server
- ✅ Clear error messages if not configured
- ✅ Frontend guidance to configure SMTP

---

**Status:** ✅ **IMPLEMENTED!**  
**Requirement:** **USER SMTP REQUIRED - NO GLOBAL FALLBACK**

**🎉 Each user now uses their own SMTP server!** 🚀

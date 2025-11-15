# ✅ QUOTA ERROR HANDLING - NO SILENT FAILURES

**Date:** November 15, 2025, 4:50 PM  
**Status:** ✅ **IMPLEMENTED**  
**Issue:** Quota exceeded errors were not clear to users

---

## 🔍 PROBLEM IDENTIFIED

**From Production Logs:**
```
[POST]403 oyi-backend-v2r6.onrender.com/api/v1/campaigns/
WARNING: Campaign Mthatha BnB Campaig: 1 of 12 selected leads don't have emails
INFO: "POST /api/v1/campaigns/ HTTP/1.1" 403 Forbidden
```

**Issue:** When users exceeded their email quota, they received a **403 Forbidden** error but:
- ❌ Error message might not be clear
- ❌ No logging for monitoring
- ❌ Frontend might not display proper message
- ❌ Users don't know what action to take

---

## ✅ SOLUTION IMPLEMENTED

### **1. Enhanced Error Response Structure**

**Before:**
```json
{
  "detail": {
    "message": "Email sending limit reached...",
    "quota_type": "email_sending",
    "current": 500,
    "limit": 500,
    "upgrade_required": true
  }
}
```

**After:**
```json
{
  "detail": {
    "error_code": "QUOTA_EXCEEDED",
    "message": "Email sending limit reached. Your Starter package allows 500 emails. Upgrade to send more.",
    "quota_type": "email_sending",
    "current_usage": 500,
    "quota_limit": 500,
    "remaining": 0,
    "emails_attempted": 12,
    "upgrade_required": true,
    "action_required": "Please upgrade your package to send more emails or wait for your quota to reset."
  }
}
```

---

### **2. Server-Side Logging**

**All quota exceeded errors now logged:**

```python
logger.error(
    f"QUOTA EXCEEDED - User {current_user.email} (Org {org_id}): "
    f"Attempted to send {emails_attempted} emails. "
    f"Current usage: {current}/{limit}. "
    f"Remaining: {remaining}"
)
```

**Production Logs Will Show:**
```
ERROR: QUOTA EXCEEDED - User admin@sics.co.za (Org 22): 
       Attempted to send 12 emails. 
       Current usage: 500/500. 
       Remaining: 0
```

---

## 📊 ERROR CODES & RESPONSES

### **1. Email Quota Exceeded**

**Endpoint:** `POST /api/v1/campaigns/`

**Status Code:** `403 Forbidden`

**Error Response:**
```json
{
  "detail": {
    "error_code": "QUOTA_EXCEEDED",
    "message": "Email sending limit reached. Your [Package] allows [X] emails. Upgrade to send more.",
    "quota_type": "email_sending",
    "current_usage": 500,
    "quota_limit": 500,
    "remaining": 0,
    "emails_attempted": 12,
    "upgrade_required": true,
    "action_required": "Please upgrade your package to send more emails or wait for your quota to reset."
  }
}
```

**Frontend Should Display:**
```
❌ Email Quota Exceeded

You've used 500 of 500 emails in your Starter package.

You attempted to send 12 emails, but you have 0 remaining.

Action Required:
• Upgrade your package to send more emails
• Wait for your quota to reset (next billing cycle)

[Upgrade Package] [View Usage]
```

---

### **2. Campaign Quota Exceeded**

**Endpoint:** `POST /api/v1/campaigns/`

**Status Code:** `403 Forbidden`

**Error Response:**
```json
{
  "detail": {
    "error_code": "CAMPAIGN_QUOTA_EXCEEDED",
    "message": "Campaign limit reached. Your [Package] allows [X] campaigns. Upgrade to create more.",
    "quota_type": "campaigns",
    "current_usage": 10,
    "quota_limit": 10,
    "remaining": 0,
    "upgrade_required": true,
    "action_required": "Please upgrade your package to create more campaigns."
  }
}
```

**Frontend Should Display:**
```
❌ Campaign Quota Exceeded

You've created 10 of 10 campaigns in your Starter package.

Action Required:
• Upgrade your package to create more campaigns
• Delete old campaigns to free up space

[Upgrade Package] [Manage Campaigns]
```

---

### **3. Lead Quota Exceeded**

**Endpoint:** `POST /api/v1/leads/`

**Status Code:** `403 Forbidden`

**Error Response:**
```json
{
  "detail": {
    "error_code": "LEAD_QUOTA_EXCEEDED",
    "message": "Lead limit reached. Your [Package] allows [X] leads. Upgrade to add more.",
    "quota_type": "lead_generation",
    "current_usage": 1000,
    "quota_limit": 1000,
    "remaining": 0,
    "upgrade_required": true,
    "action_required": "Please upgrade your package to add more leads."
  }
}
```

**Frontend Should Display:**
```
❌ Lead Quota Exceeded

You've added 1000 of 1000 leads in your Starter package.

Action Required:
• Upgrade your package to add more leads
• Delete old leads to free up space

[Upgrade Package] [Manage Leads]
```

---

## 🎯 FRONTEND IMPLEMENTATION GUIDE

### **1. Error Detection**

```typescript
// In your API client (e.g., api.ts)
try {
  const response = await axios.post('/api/v1/campaigns/', campaignData);
  return response.data;
} catch (error) {
  if (error.response?.status === 403) {
    const detail = error.response.data.detail;
    
    // Check for quota exceeded
    if (detail.error_code === 'QUOTA_EXCEEDED' || 
        detail.error_code === 'CAMPAIGN_QUOTA_EXCEEDED' ||
        detail.error_code === 'LEAD_QUOTA_EXCEEDED') {
      
      // Show quota exceeded modal/toast
      showQuotaExceededError(detail);
      return;
    }
  }
  
  // Handle other errors
  throw error;
}
```

---

### **2. Error Display Component**

```typescript
// QuotaExceededModal.tsx
interface QuotaError {
  error_code: string;
  message: string;
  quota_type: string;
  current_usage: number;
  quota_limit: number;
  remaining: number;
  emails_attempted?: number;
  upgrade_required: boolean;
  action_required: string;
}

function QuotaExceededModal({ error }: { error: QuotaError }) {
  return (
    <Modal>
      <div className="quota-error">
        <h2>❌ {getQuotaTitle(error.quota_type)} Quota Exceeded</h2>
        
        <p className="message">{error.message}</p>
        
        <div className="usage-stats">
          <div className="stat">
            <label>Current Usage:</label>
            <span>{error.current_usage} / {error.quota_limit}</span>
          </div>
          
          <div className="stat">
            <label>Remaining:</label>
            <span>{error.remaining}</span>
          </div>
          
          {error.emails_attempted && (
            <div className="stat">
              <label>Emails Attempted:</label>
              <span>{error.emails_attempted}</span>
            </div>
          )}
        </div>
        
        <div className="action-required">
          <p>{error.action_required}</p>
        </div>
        
        <div className="actions">
          <button onClick={handleUpgrade}>
            Upgrade Package
          </button>
          <button onClick={handleViewUsage}>
            View Usage
          </button>
        </div>
      </div>
    </Modal>
  );
}

function getQuotaTitle(quotaType: string): string {
  switch (quotaType) {
    case 'email_sending': return 'Email';
    case 'campaigns': return 'Campaign';
    case 'lead_generation': return 'Lead';
    default: return 'Quota';
  }
}
```

---

### **3. Toast Notification (Alternative)**

```typescript
// For less intrusive notification
function showQuotaToast(error: QuotaError) {
  toast.error(
    <div>
      <strong>{error.message}</strong>
      <p>
        Usage: {error.current_usage}/{error.quota_limit} 
        (Remaining: {error.remaining})
      </p>
      <button onClick={handleUpgrade}>Upgrade Now</button>
    </div>,
    {
      duration: 10000, // 10 seconds
      position: 'top-center'
    }
  );
}
```

---

## 🔍 MONITORING & DEBUGGING

### **1. Production Logs**

**Search for quota errors:**
```bash
# In Render logs
grep "QUOTA EXCEEDED" logs.txt

# Example output:
ERROR: QUOTA EXCEEDED - User admin@sics.co.za (Org 22): 
       Attempted to send 12 emails. 
       Current usage: 500/500. 
       Remaining: 0

ERROR: CAMPAIGN QUOTA EXCEEDED - User admin@sics.co.za (Org 22): 
       Current campaigns: 10/10
```

---

### **2. Check User Quota Status**

```sql
-- Check organization's email quota
SELECT 
  o.id,
  o.name,
  o.email_quota_used,
  p.email_sending_limit,
  (p.email_sending_limit - o.email_quota_used) as remaining
FROM organizations o
JOIN packages p ON o.package_id = p.id
WHERE o.id = 22;

-- Check campaign count
SELECT COUNT(*) as campaign_count
FROM campaigns
WHERE organization_id = 22;

-- Check lead count
SELECT COUNT(*) as lead_count
FROM leads
WHERE organization_id = 22;
```

---

### **3. Reset Quota (Admin Only)**

```sql
-- Reset email quota for organization
UPDATE organizations
SET email_quota_used = 0
WHERE id = 22;

-- Or increase package limit
UPDATE packages
SET email_sending_limit = 1000
WHERE id = (SELECT package_id FROM organizations WHERE id = 22);
```

---

## ✅ VERIFICATION CHECKLIST

### **Backend:**
- [x] Error code added to all quota responses
- [x] Detailed error messages with usage stats
- [x] Server-side logging for all quota errors
- [x] `action_required` field in all responses
- [x] `remaining` field calculated correctly

### **Frontend (TODO):**
- [ ] Detect 403 errors with quota error codes
- [ ] Display quota exceeded modal/toast
- [ ] Show current usage and remaining quota
- [ ] Provide "Upgrade Package" action
- [ ] Provide "View Usage" action
- [ ] Handle all three quota types (email, campaign, lead)

---

## 🚀 DEPLOYMENT STATUS

**Backend Changes:** ✅ **COMPLETE**

**Files Modified:**
1. `app/api/v1/campaigns.py` - Enhanced email & campaign quota errors
2. `app/api/v1/leads.py` - Enhanced lead quota errors

**Changes:**
- ✅ Added `error_code` field
- ✅ Added `current_usage` and `quota_limit` fields
- ✅ Added `remaining` field (with max(0, ...) to prevent negative)
- ✅ Added `emails_attempted` field (for email quota)
- ✅ Added `action_required` field
- ✅ Added server-side logging with ERROR level

**Frontend Changes:** ⚠️ **REQUIRED**

The frontend needs to:
1. Detect quota exceeded errors (403 with error_code)
2. Display user-friendly error messages
3. Show usage statistics
4. Provide upgrade action

---

## 📝 EXAMPLE PRODUCTION SCENARIO

**User Action:**
```
User tries to create campaign with 12 leads
Current email usage: 500/500
```

**Backend Response:**
```json
HTTP 403 Forbidden
{
  "detail": {
    "error_code": "QUOTA_EXCEEDED",
    "message": "Email sending limit reached. Your Starter package allows 500 emails. Upgrade to send more.",
    "quota_type": "email_sending",
    "current_usage": 500,
    "quota_limit": 500,
    "remaining": 0,
    "emails_attempted": 12,
    "upgrade_required": true,
    "action_required": "Please upgrade your package to send more emails or wait for your quota to reset."
  }
}
```

**Backend Logs:**
```
ERROR: QUOTA EXCEEDED - User admin@sics.co.za (Org 22): 
       Attempted to send 12 emails. 
       Current usage: 500/500. 
       Remaining: 0
```

**Frontend Should Show:**
```
┌─────────────────────────────────────────┐
│  ❌ Email Quota Exceeded                │
│                                         │
│  You've used 500 of 500 emails in      │
│  your Starter package.                  │
│                                         │
│  You attempted to send 12 emails,      │
│  but you have 0 remaining.              │
│                                         │
│  Action Required:                       │
│  • Upgrade your package                 │
│  • Wait for quota reset                 │
│                                         │
│  [Upgrade Package]  [View Usage]        │
└─────────────────────────────────────────┘
```

---

## 🎊 CONCLUSION

**Status:** ✅ **NO MORE SILENT FAILURES**

**Backend:** ✅ Complete
- All quota errors now have detailed responses
- All quota errors logged for monitoring
- Clear error codes for frontend detection
- Action-required messages for users

**Frontend:** ⚠️ Needs Implementation
- Detect quota error codes
- Display user-friendly modals/toasts
- Show usage statistics
- Provide upgrade actions

**Result:** Users will now clearly see when they've exceeded their quota and know exactly what action to take!

---

**Implemented by:** Cascade AI  
**Date:** November 15, 2025, 4:50 PM  
**Status:** BACKEND COMPLETE ✅ | FRONTEND PENDING ⚠️

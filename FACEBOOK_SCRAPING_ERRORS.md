# 🔴 FACEBOOK SCRAPING FAILURES - ROOT CAUSE ANALYSIS

**Date:** November 7, 2025  
**Status:** BROKEN - Multiple Issues Found  
**Severity:** CRITICAL

---

## 🎯 ERROR #1: Organization Model Missing Field

### **Error Message:**
```
'Organization' object has no attribute 'lead_generation_used'
```

### **Location:**
- File: `app/workers/scraping_tasks.py`
- Line 919: `if organization.lead_generation_used >= organization.lead_generation_limit:`
- Line 1025: `organization.lead_generation_used += 1`

### **Problem:**
The scraping task tries to access `lead_generation_used` but this field doesn't exist in the Organization model.

### **Evidence:**
Task Results from Redis show 3 failed attempts:
```
Task ID: e83449da-0a8d-4569-a14e-b39b841c05c1
State: SUCCESS
Result: {'success': False, 'error': "'Organization' object has no attribute 'lead_generation_used'"}
```

### **Fix Required:**
Either:
1. **Option A:** Add `lead_generation_used` field to Organization model + migration
2. **Option B:** Calculate usage from leads count (like the API does)

---

## 🔴 ERROR #2: Lead Model Field Mismatch

### **Location:**
- File: `app/workers/scraping_tasks.py`
- Lines 1005-1020

### **Problem:**
The task tries to create Lead with fields that don't exist in the database schema.

###  **Code Attempting:**
```python
lead = Lead(
    organization_id=organization_id,
    created_by_user_id=user_id,
    company=lead_data.get("company"),         # ✅ EXISTS
    email=lead_data.get("email"),             # ✅ EXISTS
    phone=lead_data.get("phone"),             # ✅ EXISTS
    website=lead_data.get("website"),         # ✅ EXISTS
    address=lead_data.get("address"),         # ❌ DOESN'T EXIST!
    city=lead_data.get("city"),               # ❌ DOESN'T EXIST!
    facebook_url=lead_data.get("facebook_url"),  # ❌ DOESN'T EXIST!
    industry=lead_data.get("category"),       # ❌ DOESN'T EXIST!
    source="facebook",                        # ❌ WRONG! (needs source_id)
    status="new",                             # ❌ WRONG! (enum required)
    score=enrichment_service.calculate_lead_score(lead_data),  # ❌ WRONG! (field is lead_score)
    notes=f"Scraped from Facebook..."        # ✅ EXISTS
)
```

### **Actual Lead Model Fields:**

**Required:**
- `first_name` - String (missing in scraper!)
- `last_name` - String (missing in scraper!)
- `organization_id` - Integer ✓
- `created_by_user_id` - Integer ✓

**Optional Fields That Exist:**
- `email` ✓
- `phone` ✓
- `company` ✓
- `job_title`
- `website` ✓
- `linkedin_profile`
- `notes` ✓
- `tags`
- `status` - Enum (LeadStatus.NEW, not string)
- `priority` - Enum
- `lead_score` - Integer (not "score")
- `source_id` - FK Integer (not "source" string)
- `source_details` - Text

**Fields That Don't Exist:**
- ❌ `address`
- ❌ `city`
- ❌ `facebook_url`
- ❌ `industry`
- ❌ `source` (only `source_id` exists)
- ❌ `score` (only `lead_score` exists)

---

## 📊 COMPARISON WITH GOOGLE MAPS SCRAPER

Let me check how Google Maps scraper handles this (it works):

**Google Maps Scraper** likely:
1. Uses correct field names
2. Handles required fields (first_name, last_name)
3. Uses source_id or source_details correctly
4. Uses LeadStatus enum properly

---

## 🔍 INVESTIGATION RESULTS

### **Task Flow:**
1. ✅ User enters "hotels" + "East London, South African"
2. ✅ Frontend calls `/api/v1/scraping/facebook-pages`
3. ✅ API creates Celery task
4. ✅ Task starts (`scrape_facebook_pages_task`)
5. ❌ Task fails at quota check (line 919)
6. ❌ Returns: `{'success': False, 'error': '...'}`
7. ❌ No leads created
8. ❌ Frontend shows "Generating Leads..." but never completes

### **Why It Appears to Hang:**
- Task completes with "SUCCESS" state (Celery level)
- But returns `{'success': False}` (application level)
- Frontend polls for completion
- Gets result but it's an error
- Doesn't show proper error message to user

---

## ✅ THE FIX

### **Step 1: Fix Organization Quota Check**

**Option A - Add field (requires migration):**
```python
# Add to Organization model
lead_generation_used = Column(Integer, default=0)
```

**Option B - Calculate from database (no migration):**
```python
# Replace lines 919-924 in scraping_tasks.py
from datetime import datetime
from sqlalchemy import func

# Calculate current usage
now = datetime.utcnow()
start_of_month = datetime(now.year, now.month, 1)
leads_this_month = db.query(func.count(Lead.id)).filter(
    Lead.organization_id == organization.id,
    Lead.created_at >= start_of_month
).scalar() or 0

# Check quota
if leads_this_month >= organization.lead_generation_limit:
    return {"success": False, "error": f"Quota exceeded: {leads_this_month}/{organization.lead_generation_limit}"}

available_quota = organization.lead_generation_limit - leads_this_month
max_results = min(max_results, available_quota)
```

### **Step 2: Fix Lead Creation**

```python
# Replace lines 1005-1020 in scraping_tasks.py

# Extract first/last name from company name or use defaults
company_name = lead_data.get("company", "Unknown Business")
name_parts = company_name.split()
first_name = name_parts[0] if name_parts else "Business"
last_name = " ".join(name_parts[1:]) if len(name_parts) > 1 else "Owner"

# Create lead with correct fields
lead = Lead(
    # Required fields
    first_name=first_name,
    last_name=last_name,
    organization_id=organization_id,
    created_by_user_id=user_id,
    
    # Optional contact info
    company=lead_data.get("company"),
    email=lead_data.get("email"),
    phone=lead_data.get("phone"),
    website=lead_data.get("website"),
    
    # Use linkedin_profile for facebook URL (or add to notes)
    linkedin_profile=lead_data.get("facebook_url"),  # Reuse this field
    
    # Lead details
    status=LeadStatus.NEW,  # Use enum, not string
    priority=LeadPriority.MEDIUM,
    lead_score=enrichment_service.calculate_lead_score(lead_data),  # Correct field name
    
    # Source tracking (use source_details since we don't have source_id)
    source_details=f"facebook:{lead_data.get('facebook_url', '')}",
    
    # Additional info in notes
    notes=f"""Scraped from Facebook
Company: {lead_data.get('company', 'N/A')}
Location: {lead_data.get('city', 'N/A')}
Category: {lead_data.get('category', 'N/A')}
Rating: {lead_data.get('rating', 'N/A')}
Likes: {lead_data.get('likes', 'N/A')}
Facebook URL: {lead_data.get('facebook_url', 'N/A')}
""",
    
    # Tags for filtering
    tags=f"facebook,{lead_data.get('category', 'business')}"
)
```

### **Step 3: Remove Quota Update**

Remove or fix line 1025:
```python
# Remove this line (it fails):
# organization.lead_generation_used += 1

# We're calculating quota from leads count, so no need to update
```

---

## 📋 IMPLEMENTATION CHECKLIST

```
[ ] Fix Organization quota check (Option B - no migration needed)
[ ] Fix Lead creation with correct fields
[ ] Add first_name and last_name (required)
[ ] Use LeadStatus.NEW enum (not string)
[ ] Use lead_score (not score)
[ ] Remove invalid fields (address, city, facebook_url, industry)
[ ] Store Facebook URL in linkedin_profile or notes
[ ] Store location/category in notes
[ ] Remove organization.lead_generation_used increment
[ ] Test with sample Facebook scraping
[ ] Verify leads are created successfully
[ ] Check lead data is complete
```

---

## 🧪 TESTING PLAN

After fixing:

1. **Clear Redis cache**
   ```bash
   redis-cli FLUSHALL
   ```

2. **Restart Celery worker**
   ```bash
   # Kill existing
   pkill -f celery
   # Start new
   celery -A app.core.celery_app worker --loglevel=info -Q campaigns,email,scraping,celery
   ```

3. **Test Facebook scraping**
   - Go to Lead Generation
   - Select Facebook
   - Enter: "restaurants" + "Miami, FL"
   - Click Generate
   - Should create leads successfully

4. **Verify results**
   - Check database for new leads
   - Verify all required fields are set
   - Check notes contain Facebook data
   - Verify no errors in Celery logs

---

## 🎯 SUMMARY

### **Issues Found:**
1. ❌ Organization.lead_generation_used doesn't exist
2. ❌ Lead creation uses wrong/missing fields
3. ❌ Required fields (first_name, last_name) not set
4. ❌ Using string "new" instead of LeadStatus.NEW enum
5. ❌ Using "score" instead of "lead_score"
6. ❌ Trying to set non-existent fields

### **Impact:**
- Facebook scraping task starts ✓
- Task fails at quota check ❌
- Even if quota passed, Lead creation would fail ❌
- No leads created ❌
- User sees "Generating..." forever ❌

### **Fix Complexity:**
- Medium - requires code changes in scraping_tasks.py
- No database migrations needed (Option B)
- ~50 lines of code to fix
- 30 minutes to implement + test

### **Priority:**
🔴 CRITICAL - Feature completely broken

---

**Next Step:** Implement fixes (awaiting approval)

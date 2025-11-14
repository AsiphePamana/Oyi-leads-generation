# 🚨 CRITICAL: DATA ISOLATION BUG

**Date:** November 14, 2025  
**Severity:** 🔴 **CRITICAL - DATA PRIVACY VIOLATION**  
**Status:** ⚠️ **ACTIVE BUG IN PRODUCTION**

---

## 🚨 CRITICAL ISSUE

### **THE BUG:**
**Users within the same organization can see and update each other's leads!**

### **What's Happening:**
1. User A searches "BnB in Queenstown" → Creates 15 leads
2. User B (different user, same organization) searches "BnB in Queenstown"
3. System detects User A's leads as "duplicates"
4. **User B's search UPDATES User A's leads instead of creating new ones**
5. User B only gets 2 new leads (the 11 others were User A's leads)

---

## 🔍 ROOT CAUSE

### **File:** `app/services/lead_deduplication_service.py`

**Lines 219-226 (Email Duplicate Check):**
```python
if email:
    existing = db.query(Lead).filter(
        Lead.email == email,
        Lead.organization_id == organization_id,  # ← Only filters by organization
        Lead.is_active == True
    ).first()
    # ❌ MISSING: Lead.created_by_user_id == user_id
```

**Lines 232-239 (Phone Duplicate Check):**
```python
if phone:
    existing = db.query(Lead).filter(
        Lead.phone.ilike(f"%{clean_phone[-9:]}%"),
        Lead.organization_id == organization_id,  # ← Only filters by organization
        Lead.is_active == True
    ).first()
    # ❌ MISSING: Lead.created_by_user_id == user_id
```

**Lines 244-248 (Business Name Check):**
```python
potential_duplicates = db.query(Lead).filter(
    Lead.organization_id == organization_id,  # ← Only filters by organization
    Lead.is_active == True,
    Lead.company.isnot(None)
).all()
# ❌ MISSING: Lead.created_by_user_id == user_id
```

---

## 💥 IMPACT

### **Data Privacy Violation:**
```
❌ User A's leads are visible to User B
❌ User B can update User A's leads
❌ Users share the same lead pool
❌ No data isolation between users
```

### **Business Impact:**
```
❌ Team members can see each other's leads
❌ Lead ownership is not respected
❌ Duplicate detection crosses user boundaries
❌ Users get confused about their lead count
```

### **Example Scenario:**
```
Organization: "ABC Company"
User A (John): Searches "BnB in Queenstown" → Creates 15 leads
User B (Sarah): Searches "BnB in Queenstown" → Gets only 2 leads
                                                (11 were John's leads)

Result: Sarah's search updated John's leads!
        Sarah only got 2 new leads
        John's leads now have Sarah's scraping notes
```

---

## 🎯 EXPECTED BEHAVIOR

### **Each user should have their own leads:**
```
User A's leads: Visible only to User A
User B's leads: Visible only to User B
Admin's leads: Visible only to Admin (or all if admin has oversight)
```

### **Duplicate detection should be per-user:**
```
User A searches "BnB in Queenstown" → Creates 15 leads
User B searches "BnB in Queenstown" → Creates 15 NEW leads (not duplicates)

Both users have their own separate lead lists.
```

---

## 🔧 THE FIX

### **Solution: Add User ID to Duplicate Detection**

**File:** `app/services/lead_deduplication_service.py`

**Function signature needs user_id:**
```python
def find_duplicate_leads(
    self,
    business_name: str,
    business_address: str,
    business_type: str,
    email: Optional[str],
    phone: Optional[str],
    organization_id: int,
    user_id: int,  # ← ADD THIS
    db: Session
) -> Optional[Lead]:
```

**Update all queries to include user_id:**

**1. Email duplicate check:**
```python
if email:
    existing = db.query(Lead).filter(
        Lead.email == email,
        Lead.organization_id == organization_id,
        Lead.created_by_user_id == user_id,  # ← ADD THIS
        Lead.is_active == True
    ).first()
```

**2. Phone duplicate check:**
```python
if phone:
    clean_phone = re.sub(r'[^\d+]', '', phone)
    existing = db.query(Lead).filter(
        Lead.phone.ilike(f"%{clean_phone[-9:]}%"),
        Lead.organization_id == organization_id,
        Lead.created_by_user_id == user_id,  # ← ADD THIS
        Lead.is_active == True
    ).first()
```

**3. Business name check:**
```python
potential_duplicates = db.query(Lead).filter(
    Lead.organization_id == organization_id,
    Lead.created_by_user_id == user_id,  # ← ADD THIS
    Lead.is_active == True,
    Lead.company.isnot(None)
).all()
```

---

## 📝 IMPLEMENTATION STEPS

### **Step 1: Update lead_deduplication_service.py**

Add `user_id` parameter and filter all queries by it.

### **Step 2: Update scraping_tasks.py**

Pass `user_id` to `find_duplicate_leads()`:

```python
existing_lead = dedup_service.find_duplicate_leads(
    business_name=company_name,
    business_address=business_address,
    business_type=query,
    email=email,
    phone=phone,
    organization_id=organization_id,
    user_id=user_id,  # ← ADD THIS
    db=db
)
```

### **Step 3: Test**

1. User A creates leads
2. User B searches same query
3. Verify User B gets NEW leads (not updates to User A's leads)
4. Verify both users have separate lead lists

---

## 🧪 TEST CASE

### **Before Fix:**
```
User A (ID: 1): Searches "BnB in Queenstown"
Result: 15 leads created

User B (ID: 2): Searches "BnB in Queenstown"
Result: 2 created, 11 updated (User A's leads)
Bug: User B updated User A's leads! ❌
```

### **After Fix:**
```
User A (ID: 1): Searches "BnB in Queenstown"
Result: 15 leads created (owned by User A)

User B (ID: 2): Searches "BnB in Queenstown"
Result: 15 leads created (owned by User B)
Success: Each user has their own leads! ✅
```

---

## ⚠️ ADDITIONAL CONCERNS

### **Lead Listing Queries:**

Check if lead listing also filters by user:

```python
# In lead routes/controllers
leads = db.query(Lead).filter(
    Lead.organization_id == organization_id,
    Lead.created_by_user_id == user_id,  # ← Is this present?
    Lead.is_active == True
).all()
```

If not, users can see ALL leads in the organization!

---

## 🚀 DEPLOYMENT PRIORITY

**Priority:** 🔴 **CRITICAL - IMMEDIATE**

**Why:**
- Data privacy violation
- Users can modify each other's data
- Affects all users in production
- Breaks fundamental data isolation

**Action Required:**
1. Implement fix immediately
2. Test thoroughly
3. Deploy to production ASAP
4. Notify affected users (if needed)

---

## 📊 AFFECTED USERS

**Current Render Scenario:**
```
Organization ID: 1 (likely)
User A: Created leads previously
User B: Just searched and got only 2 leads
Issue: User B's search updated User A's 11 leads
```

**Check database:**
```sql
SELECT 
    created_by_user_id,
    COUNT(*) as lead_count,
    MAX(updated_at) as last_updated
FROM leads
WHERE organization_id = 1
  AND address LIKE '%Queenstown%'
GROUP BY created_by_user_id;
```

This will show which users' leads were affected.

---

## ✅ VERIFICATION CHECKLIST

After implementing fix:

- [ ] `find_duplicate_leads()` accepts `user_id` parameter
- [ ] All duplicate queries filter by `created_by_user_id`
- [ ] `scraping_tasks.py` passes `user_id` to duplicate check
- [ ] Lead listing queries filter by `created_by_user_id`
- [ ] Test: User A and User B get separate leads
- [ ] Test: User A cannot see User B's leads
- [ ] Deploy to Render
- [ ] Verify in production

---

## 🎯 CONCLUSION

**This is a CRITICAL data isolation bug.**

**Impact:** Users within the same organization share leads and can update each other's data.

**Fix:** Add `user_id` filter to all duplicate detection queries.

**Priority:** Implement immediately.

**Status:** Ready to fix with your approval.

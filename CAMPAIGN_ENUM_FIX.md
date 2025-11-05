# 🚨 CAMPAIGN CREATION ERROR: Enum Mismatch

## **ERROR:**
```
invalid input value for enum campaigntype: "one_time"
```

---

## 🔍 **ROOT CAUSE ANALYSIS:**

### **What Happened:**
User tried to create a campaign → Backend tried to insert `campaign_type='one_time'` → Database rejected it

### **Why It Failed:**

**Python Model (Correct):**
```python
class CampaignType(str, Enum):
    ONE_TIME = "one_time"      # ✅ Code expects this
    SEQUENCE = "sequence"
    DRIP = "drip"
    FOLLOW_UP = "follow_up"
```

**Database Enum (Outdated):**
```sql
-- Database only has old values, missing "one_time"
CREATE TYPE campaigntype AS ENUM (...);  -- ❌ Doesn't include "one_time"
```

**Result:** Schema mismatch → Database error

---

## 🎯 **THE PROBLEM:**

The database enum was either:
1. Never created with the correct values
2. Created before the Python model was updated
3. Out of sync due to failed migration

**This is a database schema migration issue**, not a code bug!

---

## ✅ **THE FIX:**

### **Option 1: Run the Fix Script (RECOMMENDED)**

**On Render Shell (`oyi-backend-v2r6`):**
```bash
python fix_campaign_type_enum.py
```

**Expected Output:**
```
================================================================================
🔧 FIXING CAMPAIGN TYPE ENUM
================================================================================

📊 Checking current campaigntype enum values...
   Current values: []
   Expected values: ['one_time', 'sequence', 'drip', 'follow_up']

⚠️  Missing values: ['one_time', 'sequence', 'drip', 'follow_up']
   Recreating enum with all required values...
   ✅ Enum recreated with all values
   ✅ Campaigns table column updated

📋 Final enum values: ['one_time', 'sequence', 'drip', 'follow_up']

================================================================================
✅ SUCCESS! Campaign type enum fixed
================================================================================

🎯 You can now create campaigns with type: one_time, sequence, drip, follow_up
🚀 Try creating a campaign again - it should work now!
```

---

### **Option 2: Manual SQL (If Script Fails)**

**On Render Shell:**
```bash
psql $DATABASE_URL
```

**Run these commands:**
```sql
-- Check current enum values
SELECT enumlabel 
FROM pg_enum 
WHERE enumtypid = (SELECT oid FROM pg_type WHERE typname = 'campaigntype');

-- Fix the enum
BEGIN;

-- Convert column to varchar temporarily
ALTER TABLE campaigns ALTER COLUMN campaign_type DROP DEFAULT;
ALTER TABLE campaigns ALTER COLUMN campaign_type TYPE VARCHAR;

-- Drop old enum
DROP TYPE IF EXISTS campaigntype CASCADE;

-- Create new enum with all values
CREATE TYPE campaigntype AS ENUM (
    'one_time',
    'sequence',
    'drip',
    'follow_up'
);

-- Restore column type
ALTER TABLE campaigns 
  ALTER COLUMN campaign_type TYPE campaigntype 
  USING campaign_type::text::campaigntype;

-- Set default
ALTER TABLE campaigns 
  ALTER COLUMN campaign_type SET DEFAULT 'one_time'::campaigntype;

COMMIT;
```

**Verify:**
```sql
SELECT enumlabel 
FROM pg_enum 
WHERE enumtypid = (SELECT oid FROM pg_type WHERE typname = 'campaigntype')
ORDER BY enumsortorder;
```

**Should return:**
```
 enumlabel  
------------
 one_time
 sequence
 drip
 follow_up
```

---

## 🧪 **TESTING AFTER FIX:**

### **Test 1: Create Simple Campaign**

1. Go to: https://oyi-frontend-v2r6.onrender.com/campaigns
2. Click: "+ Create Campaign"
3. Fill in:
   - Name: "Test Campaign"
   - Subject: "Test Email"
   - Body: "This is a test"
   - Type: "One Time" (default)
4. Click: "Create"
5. **Expected:** ✅ Campaign created successfully

### **Test 2: Send Campaign**

1. Select leads with emails
2. Click: "Send Campaign"
3. **Expected:** ✅ Emails queued and sending

### **Test 3: Check Campaign Status**

1. Go to: Campaigns page
2. **Expected:** See your new campaign
3. **Expected:** Status shows "Running" or "Completed"

---

## 📊 **WHAT THE ERROR SHOWED:**

```
INFO:  Campaign config: send_immediately=True, batch_size=50
ERROR: invalid input value for enum campaigntype: "one_time"

INSERT INTO campaigns (..., campaign_type, ...) 
VALUES (..., 'one_time', ...)
       ^^^^^^^^^^^^^^^^
       Database doesn't recognize this value!
```

**Translation:**
- ✅ Frontend sent request correctly
- ✅ Backend received data correctly
- ✅ Backend tried to insert correctly
- ❌ Database enum doesn't have "one_time" value

---

## 🔧 **WHY THIS HAPPENS:**

### **Common Causes:**

1. **Missing Migration:**
   - Alembic migration wasn't run
   - Database schema not up to date

2. **Manual Schema Changes:**
   - Database was created manually
   - Enum values not included

3. **Database Reset:**
   - Database was dropped and recreated
   - Migrations not rerun

---

## 🚀 **PREVENTION:**

### **For Future:**

1. **Always run migrations on deploy:**
   ```bash
   alembic upgrade head
   ```

2. **Check enum values match model:**
   ```python
   # In migrations/versions/xxx_campaign_type_enum.py
   def upgrade():
       op.execute("""
           CREATE TYPE campaigntype AS ENUM (
               'one_time',
               'sequence', 
               'drip',
               'follow_up'
           )
       """)
   ```

3. **Verify after deployment:**
   ```sql
   SELECT * FROM pg_enum WHERE enumtypid = 
     (SELECT oid FROM pg_type WHERE typname = 'campaigntype');
   ```

---

## 📋 **COMPLETE FIX CHECKLIST:**

- [ ] Run `python fix_campaign_type_enum.py` on Render Shell
- [ ] Verify: Enum values show: one_time, sequence, drip, follow_up
- [ ] Test: Create new campaign
- [ ] Test: Campaign appears in list
- [ ] Test: Send campaign to leads
- [ ] Test: Check emails are sent

---

## 🎯 **RELATED FIXES NEEDED:**

### **Also Check `campaignstatus` Enum:**

If you see similar errors for campaign status:
```bash
python fix_campaign_enum.py  # Existing script
```

**Expected values:**
- draft
- scheduled
- running
- paused
- completed
- cancelled
- failed

---

## 💡 **UNDERSTANDING ENUM ERRORS:**

### **Error Pattern:**
```
invalid input value for enum ENUM_NAME: "VALUE"
```

### **Meaning:**
1. Code is trying to use "VALUE"
2. Database enum "ENUM_NAME" doesn't have "VALUE"
3. Need to add "VALUE" to database enum

### **Solution:**
1. Check Python model for expected values
2. Check database for actual enum values
3. Update database enum to match Python model

---

## 🎓 **TECHNICAL DETAILS:**

### **PostgreSQL Enums:**

**Enums are immutable** in PostgreSQL. You cannot just add values; you must:
1. Convert column to VARCHAR temporarily
2. Drop old enum
3. Create new enum with all values
4. Convert column back to enum type

**That's why the fix script is complex!**

---

## ✅ **AFTER RUNNING THE FIX:**

### **Expected Results:**

1. **No more enum errors** ✅
2. **Campaigns create successfully** ✅
3. **Emails send correctly** ✅
4. **All campaign types work:** one_time, sequence, drip, follow_up ✅

---

## 🚨 **IF FIX DOESN'T WORK:**

### **Troubleshooting:**

**1. Check for existing campaigns:**
```sql
SELECT id, name, campaign_type FROM campaigns LIMIT 10;
```

If you see campaigns with invalid types, update them:
```sql
UPDATE campaigns SET campaign_type = 'one_time'::campaigntype 
WHERE campaign_type IS NULL;
```

**2. Check for column locks:**
```sql
SELECT * FROM pg_locks WHERE relation = 'campaigns'::regclass;
```

If locked, restart services or wait for lock to clear.

**3. Check permissions:**
```sql
SELECT has_table_privilege('your_user', 'campaigns', 'UPDATE');
```

Should return `true`.

---

## 📞 **QUICK REFERENCE:**

### **Error:**
```
invalid input value for enum campaigntype: "one_time"
```

### **Fix:**
```bash
python fix_campaign_type_enum.py
```

### **Verify:**
```sql
SELECT enumlabel FROM pg_enum 
WHERE enumtypid = (SELECT oid FROM pg_type WHERE typname = 'campaigntype');
```

### **Expected:**
```
one_time
sequence
drip
follow_up
```

---

**Run the fix now and campaigns will work!** 🚀

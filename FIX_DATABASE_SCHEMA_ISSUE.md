# 🔧 Fix Database Schema Issue - Missing Campaigns.status Column

**Error:** `column campaigns.status does not exist`

**Root Cause:** Production database schema is outdated and missing the `status` column in the `campaigns` table

---

## 🐛 **THE PROBLEM**

### **Error Details:**
```
psycopg2.errors.UndefinedColumn: column campaigns.status does not exist
LINE 2: ...mpaigns.campaign_type AS campaigns_campaign_type, campaigns....
```

### **What's Happening:**
1. Code expects `campaigns.status` column to exist
2. Production database doesn't have this column
3. Query fails when trying to filter by status
4. Super admin dashboard crashes

### **Affected Endpoints:**
- `/api/v1/super-admin/dashboard/stats` - Dashboard statistics
- Any endpoint that queries Campaign.status

---

## ✅ **SOLUTION 1: Quick Fix (Immediate)**

Add error handling to gracefully handle missing column.

**Status:** ✅ **ALREADY APPLIED**

The code in `app/api/v1/super_admin.py` has been updated to:
- Try to query campaigns
- If status column doesn't exist, return 0 for active campaigns
- Prevents crashes and allows dashboard to load

**Result:**
- ✅ Dashboard will load without crashing
- ✅ Shows 0 for active campaigns (temporary)
- ✅ Other stats still work correctly

---

## ✅ **SOLUTION 2: Proper Fix (Database Migration)**

Add the missing `status` column to the production database.

### **Option A: Run Migration via Render Shell**

1. **Access Render Shell:**
   - Go to https://dashboard.render.com
   - Select: `oyi-backend-v2r6`
   - Click **Shell** tab

2. **Run SQL Migration:**
   ```sql
   ALTER TABLE campaigns 
   ADD COLUMN IF NOT EXISTS status VARCHAR(50) DEFAULT 'draft';
   
   -- Add check constraint for valid status values
   ALTER TABLE campaigns
   ADD CONSTRAINT campaigns_status_check 
   CHECK (status IN ('draft', 'scheduled', 'running', 'paused', 'completed', 'cancelled', 'failed'));
   ```

3. **Verify:**
   ```sql
   SELECT column_name, data_type 
   FROM information_schema.columns 
   WHERE table_name = 'campaigns' AND column_name = 'status';
   ```

### **Option B: Use Alembic Migration**

1. **Create Migration Script:**
   ```bash
   # On local machine
   alembic revision -m "add_status_column_to_campaigns"
   ```

2. **Edit the generated migration file:**
   ```python
   def upgrade():
       op.add_column('campaigns', 
           sa.Column('status', sa.String(50), nullable=False, server_default='draft')
       )
       
       # Add enum constraint
       op.execute("""
           ALTER TABLE campaigns
           ADD CONSTRAINT campaigns_status_check 
           CHECK (status IN ('draft', 'scheduled', 'running', 'paused', 'completed', 'cancelled', 'failed'))
       """)

   def downgrade():
       op.drop_constraint('campaigns_status_check', 'campaigns')
       op.drop_column('campaigns', 'status')
   ```

3. **Run Migration on Production:**
   ```bash
   # In Render Shell
   alembic upgrade head
   ```

### **Option C: Manual SQL via Database Client**

1. **Connect to Production Database:**
   - Get DATABASE_URL from Render environment variables
   - Use psql or pgAdmin

2. **Run SQL:**
   ```sql
   -- Add status column
   ALTER TABLE campaigns 
   ADD COLUMN status VARCHAR(50) DEFAULT 'draft' NOT NULL;
   
   -- Add constraint
   ALTER TABLE campaigns
   ADD CONSTRAINT campaigns_status_check 
   CHECK (status IN ('draft', 'scheduled', 'running', 'paused', 'completed', 'cancelled', 'failed'));
   
   -- Update existing rows
   UPDATE campaigns SET status = 'draft' WHERE status IS NULL;
   ```

---

## 🚀 **DEPLOYMENT STEPS**

### **Step 1: Deploy Quick Fix (Immediate)**

```bash
# Commit the error handling fix
git add app/api/v1/super_admin.py
git commit -m "Fix: Add error handling for missing campaigns.status column"
git push origin main
```

**Result:** Dashboard will load without crashing

### **Step 2: Apply Database Migration (When Ready)**

Choose one of the options above (A, B, or C) to add the missing column.

**Result:** Full functionality restored, active campaigns count will be accurate

---

## 🔍 **VERIFICATION**

### **After Quick Fix:**

1. **Test Dashboard:**
   - Go to: https://oyi-frontend-v2r6.onrender.com/super-admin/dashboard
   - Should load without errors
   - Active campaigns shows 0 (temporary)

2. **Check Logs:**
   - No more `UndefinedColumn` errors
   - Dashboard stats load successfully

### **After Database Migration:**

1. **Test SQL:**
   ```sql
   -- Verify column exists
   SELECT * FROM campaigns LIMIT 1;
   
   -- Test status filter
   SELECT COUNT(*) FROM campaigns WHERE status IN ('running', 'scheduled');
   ```

2. **Test Dashboard:**
   - Active campaigns count should be accurate
   - No errors in logs

---

## 📋 **OTHER POTENTIAL MISSING COLUMNS**

While fixing this, check if other columns might be missing:

### **Check All Tables:**

```sql
-- Compare model vs database
SELECT table_name, column_name, data_type 
FROM information_schema.columns 
WHERE table_schema = 'public'
ORDER BY table_name, ordinal_position;
```

### **Common Missing Columns:**

Check these tables for potential issues:
- `campaigns.status` ✅ (Fixed)
- `users.is_email_verified`
- `organizations.is_active`
- `packages.is_trial`
- `email_sends.sent_at`

---

## ⚠️ **PREVENTION**

To prevent this in the future:

### **1. Use Alembic Migrations:**

Always create migrations for schema changes:
```bash
alembic revision --autogenerate -m "description"
alembic upgrade head
```

### **2. Test Migrations Locally:**

Before deploying:
```bash
# Test upgrade
alembic upgrade head

# Test downgrade
alembic downgrade -1

# Re-upgrade
alembic upgrade head
```

### **3. Run Migrations on Deploy:**

Add to Render build command:
```bash
# In Render dashboard → Settings → Build Command
pip install -r requirements.txt && alembic upgrade head
```

### **4. Keep Schema in Sync:**

- Always run migrations before deploying code changes
- Document schema changes in migration files
- Test on staging before production

---

## 🎯 **SUMMARY**

### **Immediate Fix (Applied):**
- ✅ Added error handling in `super_admin.py`
- ✅ Dashboard won't crash anymore
- ✅ Shows 0 for active campaigns temporarily

### **Proper Fix (To Do):**
- [ ] Add `status` column to campaigns table
- [ ] Run database migration
- [ ] Verify all functionality works
- [ ] Test active campaigns count

### **Long-term:**
- [ ] Set up automatic migrations on deploy
- [ ] Create missing migrations for all schema changes
- [ ] Test migrations in staging environment

---

## 📞 **QUICK COMMANDS**

### **Deploy Quick Fix:**
```bash
git add app/api/v1/super_admin.py
git commit -m "Fix: Handle missing campaigns.status column"
git push origin main
```

### **Add Column (Render Shell):**
```sql
ALTER TABLE campaigns ADD COLUMN IF NOT EXISTS status VARCHAR(50) DEFAULT 'draft';
```

### **Verify Column:**
```sql
\d campaigns
```

---

**Created:** November 4, 2025, 8:10 PM  
**Issue:** Missing campaigns.status column  
**Status:** Quick fix applied, database migration pending  
**Impact:** Dashboard now loads, full fix requires migration

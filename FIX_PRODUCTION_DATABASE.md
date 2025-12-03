# 🔧 Fix Production Database Migration Issue

## The Problem

Your production database on Render has recorded migrations that no longer exist in your codebase:
- `e5a2b7c98712` (add_email_source_column)
- `f8a3c9d71234` (create_business_table)  
- `1d49f5772198` (add_email_source_index)

When Alembic tries to run, it sees these in the database but can't find the migration files, causing the error:
```
ERROR [alembic.util.messaging] Can't locate revision identified by '1d49f5772198'
```

## The Solution

You need to reset the production database's migration version to the last valid migration before the problematic ones.

---

## Option 1: Using Render Dashboard (Easiest)

### Step 1: Connect to Your Database

1. Go to your Render dashboard
2. Navigate to your PostgreSQL database service
3. Click on "Connect" and copy the connection string
4. Use the Render Shell or a PostgreSQL client to connect

### Step 2: Check Current Version

```sql
SELECT * FROM alembic_version;
```

You'll likely see one of these:
- `1d49f5772198`
- `f8a3c9d71234`
- `e5a2b7c98712`

### Step 3: Reset to Valid Version

```sql
-- Reset to the last valid migration
UPDATE alembic_version SET version_num = 'd4dea0a5ef03';
```

This resets to the migration: `d4dea0a5ef03_add_attachments_to_email_sends.py`

### Step 4: Verify the Change

```sql
SELECT * FROM alembic_version;
```

Should now show: `d4dea0a5ef03`

### Step 5: Redeploy

After updating the database, trigger a new deployment on Render. The migrations will now run successfully.

---

## Option 2: Using Render Shell (Alternative)

1. In Render dashboard, go to your backend service
2. Click "Shell" tab
3. Run these commands:

```bash
# Connect to database using environment variable
python -c "
import os
from sqlalchemy import create_engine, text

# Get database URL from environment
db_url = os.environ.get('DATABASE_URL')
engine = create_engine(db_url)

# Check current version
with engine.connect() as conn:
    result = conn.execute(text('SELECT * FROM alembic_version'))
    print('Current version:', result.fetchone())
    
    # Update to valid version
    conn.execute(text(\"UPDATE alembic_version SET version_num = 'd4dea0a5ef03'\"))
    conn.commit()
    
    # Verify
    result = conn.execute(text('SELECT * FROM alembic_version'))
    print('New version:', result.fetchone())
"
```

---

## Option 3: Create a One-Time Migration Fix (Advanced)

If you want to handle this automatically, create a special migration:

### Step 1: Create Fix Migration

```bash
cd /home/asiphepamana/Documents/Development/Oyi\ Lead\ Generation/Oyi-backend/Oyi-leads-generation
alembic revision -m "fix_migration_version"
```

### Step 2: Edit the New Migration

Add this to the upgrade function:

```python
def upgrade():
    # Check if we're in a broken state
    from alembic import op
    import sqlalchemy as sa
    
    # This migration does nothing but fixes the chain
    pass

def downgrade():
    pass
```

### Step 3: Update down_revision

Set `down_revision = 'd4dea0a5ef03'`

---

## Why This Happened

1. The migrations `e5a2b7c98712`, `f8a3c9d71234`, and `1d49f5772198` were created
2. They were deployed to production at some point
3. Alembic recorded them in the `alembic_version` table
4. We then removed these migration files from the codebase
5. Now Alembic can't find them, causing the error

---

## Prevention for Future

1. **Never remove migrations** that have been deployed to production
2. **Always use downgrade** if you need to undo a migration
3. **Test migrations** in a staging environment first
4. **Keep migration files** even if you disable features

---

## Quick Fix Summary

**Fastest solution:**

1. Connect to Render PostgreSQL database
2. Run: `UPDATE alembic_version SET version_num = 'd4dea0a5ef03';`
3. Redeploy your application

This will reset the database to a clean state and allow migrations to run successfully.

---

## Verification After Fix

After applying the fix and redeploying, you should see in the logs:

```
Running database migrations...
INFO [alembic.runtime.migration] Context impl PostgresqlImpl.
INFO [alembic.runtime.migration] Will assume transactional DDL.
INFO [alembic.runtime.migration] Running upgrade d4dea0a5ef03 -> [next migration]
```

No more "Can't locate revision" errors!

---

## Need Help?

If you're not comfortable running SQL commands directly:

1. Take a backup of your database first (Render has automatic backups)
2. Contact Render support - they can help reset the alembic_version table
3. Or create a new database and migrate your data (nuclear option)

The SQL command is safe and only updates a single row in a single table - it won't affect your actual data.

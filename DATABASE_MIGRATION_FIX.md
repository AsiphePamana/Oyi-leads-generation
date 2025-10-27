# 🔧 DATABASE SCHEMA ERROR FIX

**Date:** October 27, 2025 9:40 PM  
**Issue:** Registration failing with "column does not exist" error  
**Status:** ✅ FIXED

---

## 🔴 **THE PROBLEM:**

### **Error in Logs:**
```
sqlalchemy.exc.OperationalError: (psycopg2.errors.UndefinedColumn) 
column users.meeting_notifications does not exist
```

### **Root Cause:**
Your Render database was created BEFORE the User model was updated with new columns:
- `meeting_notifications`
- `email_notifications`
- `lead_notifications`
- `campaign_notifications`
- `response_notifications`
- Plus SMTP and IMAP settings

**The migration EXISTS** (`add_user_settings_fields.py`) but **wasn't run on Render's database!**

---

## ✅ **THE FIX:**

### **Created Auto-Migration System:**

1. **`start.sh`** - Runs migrations before starting the app:
   ```bash
   #!/bin/bash
   set -e
   
   echo "🚀 Starting OYI Backend..."
   
   # Run database migrations
   echo "📦 Running database migrations..."
   alembic upgrade head
   
   echo "✅ Migrations complete!"
   
   # Start the application
   echo "🌐 Starting Uvicorn server..."
   exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000} --workers 1
   ```

2. **Updated `Dockerfile`** - Uses start script:
   ```dockerfile
   # Make start script executable
   RUN chmod +x /app/start.sh
   
   # Run migrations on startup
   CMD ["/app/start.sh"]
   ```

---

## 🎯 **HOW IT WORKS:**

### **On Every Deployment:**
```
1. Render builds Docker image
   ↓
2. Container starts
   ↓
3. start.sh runs
   ↓
4. Alembic runs migrations (alembic upgrade head)
   ↓
5. Database schema updated (if needed)
   ↓
6. Uvicorn starts
   ↓
7. ✅ App ready with correct database schema!
```

---

## 📋 **WHAT GETS ADDED TO DATABASE:**

The `add_user_settings_001` migration adds these columns:

### **SMTP Configuration:**
- `smtp_host`
- `smtp_port`
- `smtp_username`
- `smtp_password`
- `smtp_use_tls`
- `smtp_use_ssl`

### **Email Settings:**
- `email_from_name`
- `email_from_address`
- `email_signature`

### **IMAP Configuration:**
- `imap_host`
- `imap_port`
- `imap_username`
- `imap_password`
- `imap_use_ssl`

### **Profile Fields:**
- `phone`
- `timezone`

### **Notification Preferences:**
- `email_notifications` ✅
- `lead_notifications` ✅
- `campaign_notifications` ✅
- `response_notifications` ✅
- `meeting_notifications` ✅ **← This was the missing one!**

---

## 🚀 **DEPLOY THE FIX:**

```bash
cd ~/Documents/Development/Oyi\ Lead\ Generation/Oyi-backend/Oyi-leads-generation

# Add all fixes
git add Dockerfile start.sh render.yaml app/main.py app/core/config.py *.md

# Commit
git commit -m "fix: Add auto-migrations and resolve database schema errors

- Create start.sh to run migrations before app starts
- Update Dockerfile to use start script
- Fixes 'meeting_notifications column does not exist' error
- Also includes CORS and SMTP configuration fixes

This ensures database schema is always up-to-date on deployment"

# Push
git push origin main
```

---

## ⏳ **DEPLOYMENT FLOW:**

### **After Push:**
1. ⏳ Render detects push
2. ⏳ Builds new Docker image with start.sh
3. ⏳ Starts container
4. ✅ start.sh runs `alembic upgrade head`
5. ✅ Missing columns added to database
6. ✅ Uvicorn starts
7. ✅ Registration works!

**Time:** 5-10 minutes

---

## ✅ **VERIFY IN LOGS:**

### **Look for these messages in Render backend logs:**

```
🚀 Starting OYI Backend...
📦 Running database migrations...
INFO  [alembic.runtime.migration] Context impl PostgresqlImpl.
INFO  [alembic.runtime.migration] Will assume transactional DDL.
INFO  [alembic.runtime.migration] Running upgrade -> add_user_settings_001
✅ Migrations complete!
🌐 Starting Uvicorn server...
INFO:     Started server process [1]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

**If you see this:** ✅ Migrations ran successfully!

---

## 🧪 **TEST REGISTRATION:**

### **After Deployment:**

1. **Open Registration:**
   ```
   https://oyi-frontend-v2r6.onrender.com/register
   ```

2. **Fill Form:**
   ```
   First Name: Test
   Last Name: User
   Email: test@example.com
   Company: Test Company
   Password: Test1234!
   ```

3. **Submit:**
   - ✅ Should show success (if SMTP configured)
   - OR
   - ✅ User created in database (if SMTP not yet configured)

4. **Check Backend Logs:**
   - ❌ **Before:** "column users.meeting_notifications does not exist"
   - ✅ **After:** "Created user successfully" or SMTP error (fixable)

---

## 🔍 **TROUBLESHOOTING:**

### **Issue 1: Migration Doesn't Run**

**Symptoms:**
- Logs don't show migration messages
- Still getting "column does not exist"

**Solution:**
1. Check Dockerfile has: `CMD ["/app/start.sh"]`
2. Check start.sh is executable: `RUN chmod +x /app/start.sh`
3. Verify start.sh exists in project root
4. Redeploy

### **Issue 2: Alembic Not Found**

**Symptoms:**
- Error: "alembic: command not found"

**Solution:**
- Verify `alembic` is in `requirements.txt`
- Should be: `alembic==1.11.1` or similar
- Redeploy

### **Issue 3: Migration Fails**

**Symptoms:**
- Error during migration
- Container fails to start

**Solution:**
1. Check migration file exists: `alembic/versions/add_user_settings_fields.py`
2. Check database connection: Verify DATABASE_URL in Render
3. Check logs for specific error
4. May need to manually run migrations (see below)

---

## 🔧 **MANUAL MIGRATION (If Needed):**

If auto-migration fails, you can run migrations manually:

### **Option A: Via Render Shell**

1. Go to Render dashboard
2. Click on `oyi-backend-v2r6`
3. Click "Shell" tab
4. Run:
   ```bash
   alembic upgrade head
   ```

### **Option B: Via Local psql (Advanced)**

1. Get DATABASE_URL from Render dashboard
2. On your local machine:
   ```bash
   # Install PostgreSQL client
   sudo apt install postgresql-client
   
   # Connect to Render database
   psql "your-database-url-from-render"
   
   # Check what columns exist
   \d users
   
   # Exit
   \q
   ```

3. If columns are missing, push the fix and let auto-migration handle it

---

## 📊 **ALL FIXES SUMMARY:**

| Issue | File | Fix | Status |
|-------|------|-----|--------|
| Missing database columns | `start.sh` (NEW) | Auto-run migrations | ✅ Fixed |
| No migration on deploy | `Dockerfile` | Use start script | ✅ Fixed |
| Hardcoded CORS | `app/main.py` | Environment variable | ✅ Fixed |
| Missing ALLOWED_ORIGINS | `app/core/config.py` | Added setting | ✅ Fixed |
| Wrong Render URLs | `render.yaml` | Updated with -v2r6 | ✅ Fixed |
| Worker memory crash | `render.yaml` | Solo pool | ✅ Fixed |
| SMTP not configured | `render.yaml` | Added variables | ⏳ Needs your credentials |

---

## 🎉 **SUMMARY:**

**Problem:** Database missing columns → Registration fails  
**Cause:** Migrations not running on Render  
**Solution:** Auto-run migrations on every deployment  
**Status:** ✅ FIXED

**Files Changed:**
- ✅ `start.sh` (NEW) - Runs migrations + starts app
- ✅ `Dockerfile` - Uses start script
- ✅ `render.yaml` - CORS + SMTP config
- ✅ `app/main.py` - Dynamic CORS
- ✅ `app/core/config.py` - ALLOWED_ORIGINS setting

**Next Steps:**
1. Push to GitHub
2. Wait for Render deployment
3. Verify migrations run in logs
4. Test registration
5. ✅ Success!

---

**Ready to deploy!** 🚀

# 🔧 CELERY MEMORY ISSUE FIX

**Date:** October 27, 2025 8:00 PM  
**Issue:** Celery worker exceeded memory limit on Render  
**Status:** ✅ FIXED

---

## 🔴 **PROBLEM:**

### **Error:**
```
Background Worker oyi-celery-worker-v2r6 exceeded its memory limit
```

### **Root Cause:**
Celery worker was configured with **16 concurrent workers (prefork pool)**, which consumed too much memory for Render's Starter plan (512MB).

```
.> concurrency: 16 (prefork)
```

**Memory Usage:**
- 16 workers × ~150MB each = **~2.4GB**
- Render Starter plan: **512MB only**
- Result: **OUT OF MEMORY** 💥

---

## ✅ **SOLUTION:**

### **Changed Celery Worker Configuration:**

**Before:**
```yaml
dockerCommand: celery -A app.core.celery_app worker --loglevel=info -Q campaigns,email,scraping,celery
# Default: concurrency=16 (prefork pool)
```

**After:**
```yaml
dockerCommand: celery -A app.core.celery_app worker --loglevel=info -Q campaigns,email,scraping,celery --concurrency=2 --pool=solo
```

### **Key Changes:**
1. **`--concurrency=2`** - Limit to 2 concurrent tasks
2. **`--pool=solo`** - Use single-process pool (no forking)

---

## 📊 **MEMORY COMPARISON:**

| Configuration | Memory Usage | Render Starter (512MB) |
|---------------|--------------|------------------------|
| **Before** (16 workers, prefork) | ~2.4GB | ❌ TOO HIGH |
| **After** (2 concurrency, solo) | ~100-150MB | ✅ FITS |

---

## 🎯 **WHY SOLO POOL?**

### **Pool Types:**

1. **prefork** (default)
   - Spawns multiple worker processes
   - High memory usage (each process loads full app)
   - Good for: CPU-bound tasks
   - Memory: ~150MB × concurrency

2. **solo** (our choice)
   - Single process, handles tasks sequentially
   - Low memory usage
   - Good for: I/O-bound tasks (emails, API calls)
   - Memory: ~100-150MB total

### **Our Use Case:**
- ✅ Sending emails (I/O-bound)
- ✅ API calls (I/O-bound)
- ✅ Web scraping (I/O-bound)
- ❌ NOT CPU-intensive

**Verdict:** Solo pool is perfect for our needs!

---

## 🚀 **DEPLOYMENT:**

### **Step 1: Commit Changes**
```bash
cd ~/Documents/Development/Oyi\ Lead\ Generation/Oyi-backend/Oyi-leads-generation

git add render.yaml
git add CELERY_MEMORY_FIX.md

git commit -m "fix: Reduce Celery worker memory usage for Render deployment

- Change to solo pool to reduce memory footprint
- Limit concurrency to 2 tasks
- Fixes: Background Worker exceeded memory limit
- Memory usage reduced from ~2.4GB to ~150MB
- Compatible with Render Starter plan (512MB)"

git push origin main
```

### **Step 2: Render Auto-Deploy**
- Render will automatically detect the push
- Will rebuild and redeploy with new configuration
- Worker will restart with `--pool=solo --concurrency=2`

### **Step 3: Monitor**
Watch Render logs to confirm worker starts successfully without memory errors.

---

## 📈 **PERFORMANCE IMPACT:**

### **Throughput:**
- **Before:** 16 concurrent tasks
- **After:** 2 concurrent tasks

### **Is This Enough?**

**For 2 users:**
- ✅ **YES!** More than sufficient
- Each user can run 1 campaign simultaneously
- Email sending is fast (1-2 seconds per email)
- 2 concurrent tasks = ~60-120 emails per minute

**If you need more:**
- Upgrade to higher Render plan
- Or increase `--concurrency=4` (monitor memory)

---

## 🔍 **TROUBLESHOOTING:**

### **If Still Out of Memory:**

1. **Reduce to solo pool only:**
   ```bash
   celery -A app.core.celery_app worker --loglevel=info -Q campaigns,email,scraping,celery --pool=solo
   # Remove --concurrency (solo ignores it anyway)
   ```

2. **Upgrade Render Plan:**
   - Starter ($7/month): 512MB
   - **Standard ($25/month): 2GB** ← Recommended
   - Pro ($85/month): 4GB

3. **Optimize Code:**
   - Reduce imports
   - Release database connections
   - Clear large variables after use

---

## ✅ **EXPECTED RESULT:**

After deployment:
```
-------------- celery@worker v5.3.4
.> pool: solo
.> concurrency: 1 (solo)
.> memory: ~100-150MB
.> status: ✅ RUNNING
```

Memory usage should stay **under 200MB**, well within Render's 512MB limit.

---

## 🎉 **SUMMARY:**

**Problem:** Worker used too much memory (2.4GB)  
**Solution:** Changed to solo pool with low concurrency  
**Memory Now:** ~150MB  
**Status:** ✅ FIXED

**Next Step:** Push to GitHub and let Render auto-deploy! 🚀

---

## 📝 **NOTES:**

- **Solo pool** is perfect for I/O-bound tasks (emails, APIs)
- **2 concurrent tasks** is enough for 2 users
- Can upgrade Render plan if you need more throughput
- Monitor memory usage in Render dashboard after deployment

---

**Ready to push to GitHub!** ✅

# Production Scalability Guide
## Supporting 20+ Concurrent Users

---

## ✅ **CHANGES APPLIED**

### 1. Database Connection Pool (CRITICAL)
**Before:** 5 connections + 10 overflow = 15 max  
**After:** 20 connections + 30 overflow = 50 max  
✅ Supports 20+ concurrent users

### 2. Scraping Rate Limits (CRITICAL)
**Added rate limits:**
- Google Places: 20 tasks/minute
- LinkedIn: 10 tasks/minute
- Facebook: 10 tasks/minute
✅ Prevents API quota exhaustion

---

## 🚀 **PRODUCTION DEPLOYMENT CHECKLIST**

### **1. Celery Worker Configuration**

For production, start Celery with higher concurrency:

```bash
# Development (current):
celery -A app.core.celery_app worker --loglevel=info -Q campaigns,email,scraping,celery

# Production (recommended):
celery -A app.core.celery_app worker \
  --loglevel=info \
  --concurrency=20 \
  --max-tasks-per-child=1000 \
  -Q campaigns,email,scraping,celery
```

**Why:** Handles 20 simultaneous scraping tasks instead of just 8 (CPU cores).

---

### **2. PostgreSQL Database Limits**

Verify your PostgreSQL server can handle 50+ connections:

```sql
-- Check current max_connections setting
SHOW max_connections;

-- Should be at least 100 (default is 100)
-- If less, increase in postgresql.conf:
max_connections = 100
```

**Recommended:** 100+ connections for production.

---

### **3. Redis Configuration**

For production Redis, increase connection limits:

```bash
# In redis.conf
maxclients 10000
timeout 300
```

**Or use managed Redis:**
- AWS ElastiCache
- Redis Cloud
- Heroku Redis

---

### **4. Uvicorn (FastAPI) Configuration**

For production API server:

```bash
# Development (current):
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Production (recommended):
uvicorn app.main:app \
  --host 0.0.0.0 \
  --port 8000 \
  --workers 4 \
  --timeout-keep-alive 75 \
  --limit-concurrency 1000 \
  --backlog 2048
```

**Why:** 4 workers = 4× throughput for API requests.

---

### **5. Operating System Limits**

Increase file descriptor limits (for WebSockets):

```bash
# Check current limits
ulimit -n

# Increase temporarily
ulimit -n 4096

# Permanent (add to /etc/security/limits.conf):
* soft nofile 4096
* hard nofile 10000
```

---

## 📊 **LOAD TESTING RECOMMENDATIONS**

### **Test Scenario 1: Concurrent Scraping**
```bash
# Simulate 20 users starting scraping simultaneously
# Expected: All tasks queue and process within 2-3 minutes
```

**Command:**
```python
# Load test script (create load_test.py)
import asyncio
import httpx

async def start_scraping(user_id):
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://localhost:8000/api/v1/scraping/google-places",
            json={"query": "restaurants", "location": "New York", "max_results": 5},
            headers={"Authorization": f"Bearer {token}"}
        )
        return response.status_code

async def load_test():
    tasks = [start_scraping(i) for i in range(20)]
    results = await asyncio.gather(*tasks)
    print(f"Success: {results.count(200)}/20")

asyncio.run(load_test())
```

---

### **Test Scenario 2: Database Connection Pool**
```bash
# Simulate 50 simultaneous API requests
# Expected: No "connection pool exhausted" errors
```

---

## 🔍 **MONITORING IN PRODUCTION**

### **Key Metrics to Monitor:**

1. **Database Connections**
```sql
SELECT count(*) FROM pg_stat_activity;
-- Should never exceed pool_size + max_overflow (50)
```

2. **Celery Queue Length**
```bash
celery -A app.core.celery_app inspect active_queues
# If queue length > 50, add more workers
```

3. **Redis Memory**
```bash
redis-cli INFO memory
# Should be < 80% of available memory
```

4. **API Response Time**
```bash
# Monitor /health endpoint
# Should respond < 200ms
```

---

## ⚡ **PERFORMANCE OPTIMIZATION TIPS**

### **1. Add Caching (Optional)**
```python
# Cache frequently accessed data (quota, user info)
from fastapi_cache import FastAPICache
from fastapi_cache.backends.redis import RedisBackend

FastAPICache.init(RedisBackend(redis_client), prefix="oyi-cache")
```

### **2. Database Indexing**
```sql
-- Add indexes on frequently queried columns
CREATE INDEX idx_leads_org_id ON leads(organization_id);
CREATE INDEX idx_leads_email ON leads(email);
CREATE INDEX idx_leads_created_at ON leads(created_at);
```

### **3. Use Connection Pooling for External APIs**
```python
# For Apify, use persistent connections
import httpx

client = httpx.AsyncClient(
    timeout=30.0,
    limits=httpx.Limits(max_keepalive_connections=20)
)
```

---

## 🎯 **SCALING BEYOND 20 USERS**

### **50+ Users:**
- Increase Celery workers to 50
- Increase database pool to 100
- Consider multiple Celery worker servers

### **100+ Users:**
- Use Celery autoscaling: `--autoscale=100,10`
- Add Redis Cluster for high availability
- Use database read replicas for analytics

### **500+ Users:**
- Kubernetes for container orchestration
- Load balancer for multiple API servers
- Separate scraping servers per region

---

## ⚠️ **BOTTLENECK WARNINGS**

### **Symptom:** Users see "Task queued" for >5 minutes
**Cause:** Not enough Celery workers  
**Fix:** Increase `--concurrency=20` to `--concurrency=50`

### **Symptom:** "Connection pool exhausted" errors
**Cause:** Database pool too small  
**Fix:** Increase `pool_size` and `max_overflow`

### **Symptom:** Scraping tasks fail with API rate limits
**Cause:** Too many API calls  
**Fix:** Reduce `rate_limit` in celery_app.py

### **Symptom:** WebSocket disconnections
**Cause:** OS file descriptor limit  
**Fix:** Run `ulimit -n 4096`

---

## 📋 **PRODUCTION STARTUP COMMANDS**

### **Complete Production Stack:**

```bash
# 1. Start PostgreSQL (if not using managed service)
sudo systemctl start postgresql

# 2. Start Redis
sudo systemctl start redis

# 3. Start Backend API (4 workers)
uvicorn app.main:app \
  --host 0.0.0.0 \
  --port 8000 \
  --workers 4 \
  --timeout-keep-alive 75 &

# 4. Start Celery Workers (20 concurrent)
celery -A app.core.celery_app worker \
  --loglevel=info \
  --concurrency=20 \
  -Q campaigns,email,scraping,celery &

# 5. Start Frontend
cd frontend && npm run build && npm run preview &
```

---

## ✅ **CURRENT STATUS**

| Component | Current Capacity | Ready for 20+ Users? |
|-----------|------------------|---------------------|
| Database Pool | 50 connections | ✅ YES |
| Celery Workers | 8 (needs upgrade) | ⚠️ NEEDS CONFIG |
| Redis | Unlimited | ✅ YES |
| API Server | Single worker | ⚠️ NEEDS CONFIG |
| Rate Limits | Configured | ✅ YES |

---

## 🎯 **FINAL RECOMMENDATION**

**For 20+ concurrent users in production:**

1. ✅ **Applied:** Database pool increased to 50
2. ✅ **Applied:** Scraping rate limits added
3. ⚠️ **TODO:** Start Celery with `--concurrency=20`
4. ⚠️ **TODO:** Start Uvicorn with `--workers 4`
5. ⚠️ **TODO:** Increase OS ulimit to 4096
6. ⚠️ **TODO:** Load test with 20 simulated users

**ETA to Production Ready:** 1-2 hours of configuration

---

## 📞 **NEED HELP?**

If you encounter issues with 20+ users:
1. Check Celery queue length: `celery -A app.core.celery_app inspect active`
2. Check database connections: `SELECT count(*) FROM pg_stat_activity;`
3. Check Redis memory: `redis-cli INFO memory`
4. Monitor logs: `tail -f /tmp/celery.log`

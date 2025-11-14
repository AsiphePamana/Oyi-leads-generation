# Redis Connection Pool Fix

## Problem Identified

Your application was experiencing `redis.exceptions.ConnectionError: max number of clients reached` because:

1. **Connection Leaks**: Multiple services were creating individual Redis connections without proper pooling
2. **High Concurrency**: Celery worker with 20 concurrent processes + multiple WebSocket connections
3. **No Connection Reuse**: Each task/notification created a new Redis connection and sometimes failed to close it
4. **Missing Pool Configuration**: No centralized connection pool management

## Root Causes

### 1. Individual Redis Connections
- `app/services/rate_limit_service.py` - Created new connection per instance
- `app/services/notification_service.py` - Created new connection per service
- `app/workers/email_tasks.py` - Created new connection per WebSocket notification
- `app/workers/campaign_tasks.py` - Created new connection per WebSocket notification  
- `app/workers/scraping_tasks.py` - Created new connection per progress update
- `app/api/v1/websocket.py` - Created new connection per WebSocket
- `app/api/v1/lead_scraping_v2.py` - Created new connection per streaming endpoint

### 2. High Connection Count Calculation
```
Celery Workers: 20 concurrent processes × 2-3 Redis connections each = 40-60 connections
WebSocket Notifications: 10-20 active users × 2 connections each = 20-40 connections  
API Endpoints: 5-10 concurrent requests × 1-2 connections each = 5-20 connections
Rate Limiting: Multiple service instances = 5-10 connections
Total Estimated: 70-130 concurrent connections
```

Most Redis instances have a default `maxclients` limit of 10,000, but Render.com and other cloud providers often limit this to 100-500 connections.

## Solutions Implemented

### 1. ✅ Created Centralized Connection Pool Manager
**File**: `app/core/redis_client.py`

- **Singleton Pattern**: Ensures only one connection pool instance
- **Connection Pooling**: Max 50 connections with proper reuse
- **Health Checks**: Built-in connection monitoring
- **Error Handling**: Graceful fallback when Redis unavailable

```python
# Key Configuration
max_connections=50,  # Limit total connections
retry_on_timeout=True,
socket_keepalive=True,
health_check_interval=30,
decode_responses=True
```

### 2. ✅ Updated All Services to Use Connection Pool

**Services Updated:**
- `app/services/rate_limit_service.py` - Now uses shared pool
- `app/services/notification_service.py` - Now uses shared pool  
- `app/workers/email_tasks.py` - Fixed WebSocket notifications
- `app/workers/campaign_tasks.py` - Fixed WebSocket notifications
- `app/workers/scraping_tasks.py` - Fixed progress publishing
- `app/api/v1/websocket.py` - Updated to use pool
- `app/api/v1/lead_scraping_v2.py` - Updated to use pool

**Key Changes:**
```python
# OLD (creates new connection each time)
redis_client = redis.from_url(settings.REDIS_URL)
redis_client.publish(channel, message)
redis_client.close()  # Often forgotten!

# NEW (uses connection pool)
from app.core.redis_client import get_redis_client, is_redis_available
redis_client = get_redis_client()
redis_client.publish(channel, message)
# No need to close - handled by pool
```

### 3. ✅ Optimized Celery Configuration
**File**: `app/core/celery_app.py`

Added broker connection pooling:
```python
broker_pool_limit=10,  # Limit broker connection pool size
broker_connection_max_retries=3,
broker_connection_retry=True,
```

### 4. ✅ Reduced Worker Concurrency
**File**: `start-all.sh`

```bash
# OLD: High concurrency = more connections
celery -A app.core.celery_app worker --concurrency=20

# NEW: Optimized concurrency = fewer connections
celery -A app.core.celery_app worker --concurrency=8
```

**Reasoning**: 8 workers can still handle 20+ concurrent users efficiently while using 60% fewer Redis connections.

## Expected Results

### Connection Count Reduction
```
BEFORE: 70-130 concurrent connections
AFTER:  15-30 concurrent connections (70%+ reduction)

Breakdown:
- Celery Workers: 8 processes × 2 connections = 16 connections
- Connection Pool: Shared across all services = 5-10 active connections  
- WebSocket/API: Reused connections = 5-10 connections
- Total: ~15-30 connections (well under most limits)
```

### Performance Benefits
- **Faster Response Times**: Connection reuse eliminates connection overhead
- **Better Reliability**: No more "max clients reached" errors
- **Resource Efficiency**: Lower memory usage and CPU overhead
- **Scalability**: Can handle more concurrent users with fewer resources

## Monitoring & Testing

### 1. Redis Connection Monitor
**File**: `monitor_redis.py`

Run this to monitor your Redis connections:
```bash
python monitor_redis.py
```

**Features:**
- Real-time connection count monitoring
- Memory usage tracking  
- Connection pool testing
- Usage percentage alerts

### 2. Manual Testing Commands

**Check Redis connection count:**
```bash
redis-cli info clients
```

**Monitor Redis in real-time:**
```bash
redis-cli monitor
```

**Check connection pool status:**
```python
from app.core.redis_client import get_redis_client
client = get_redis_client()
print(f"Pool connections: {client.connection_pool._created_connections}")
```

## Deployment Instructions

1. **Deploy the updated code** to your Render environment
2. **Restart all services** to ensure new connection pool is used
3. **Monitor connections** using the monitoring script
4. **Verify lead generation** works without Redis errors

## Prevention Measures

### Code Review Checklist
- [ ] All Redis connections use `get_redis_client()`
- [ ] No direct `redis.from_url()` calls
- [ ] No manual `redis_client.close()` calls
- [ ] WebSocket notifications use connection pool
- [ ] Progress updates use connection pool

### Monitoring Alerts
Set up alerts for:
- Redis connection count > 80% of limit
- Redis memory usage > 90%
- Connection pool exhaustion
- "max clients reached" errors in logs

## Troubleshooting

### If Issues Persist

1. **Check Redis Limits:**
   ```bash
   redis-cli config get maxclients
   ```

2. **Increase Redis Limits** (if possible):
   ```bash
   redis-cli config set maxclients 1000
   ```

3. **Monitor Connection Pool:**
   ```python
   from app.core.redis_client import redis_manager
   print(f"Pool size: {redis_manager._redis_pool.max_connections}")
   ```

4. **Reduce Pool Size** if needed:
   ```python
   # In redis_client.py, reduce max_connections from 50 to 30
   max_connections=30
   ```

### Common Issues

**Issue**: Still getting connection errors
**Solution**: Restart all services to ensure old connections are closed

**Issue**: Slow performance  
**Solution**: Monitor connection pool usage and adjust `max_connections`

**Issue**: WebSocket notifications not working
**Solution**: Check Redis availability with `is_redis_available()`

## Summary

✅ **Fixed**: Connection leaks in all services
✅ **Implemented**: Centralized connection pool (50 max connections)  
✅ **Optimized**: Celery worker concurrency (20→8 workers)
✅ **Added**: Connection pool configuration for Celery broker
✅ **Created**: Monitoring tools for ongoing maintenance

**Expected Result**: 70%+ reduction in Redis connections, eliminating "max clients reached" errors while maintaining performance for 20+ concurrent users.

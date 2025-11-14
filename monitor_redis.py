#!/usr/bin/env python3
"""
Redis Connection Monitor
Helps monitor Redis connection usage and detect potential issues
"""
import redis
import time
import logging
from app.core.config import settings
from app.core.redis_client import get_redis_client, is_redis_available

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def get_redis_info():
    """Get Redis server information"""
    try:
        if not is_redis_available():
            logger.error("❌ Redis not available via connection pool")
            return None
            
        redis_client = get_redis_client()
        info = redis_client.info()
        
        return {
            'connected_clients': info.get('connected_clients', 0),
            'max_clients': info.get('maxclients', 'unknown'),
            'used_memory_human': info.get('used_memory_human', 'unknown'),
            'keyspace_hits': info.get('keyspace_hits', 0),
            'keyspace_misses': info.get('keyspace_misses', 0),
            'total_commands_processed': info.get('total_commands_processed', 0),
            'instantaneous_ops_per_sec': info.get('instantaneous_ops_per_sec', 0),
        }
    except Exception as e:
        logger.error(f"❌ Error getting Redis info: {e}")
        return None

def monitor_connections(duration_seconds=60, interval_seconds=5):
    """Monitor Redis connections for a specified duration"""
    logger.info(f"🔍 Monitoring Redis connections for {duration_seconds} seconds...")
    logger.info(f"📊 Checking every {interval_seconds} seconds")
    logger.info("=" * 80)
    
    start_time = time.time()
    max_clients_seen = 0
    
    while time.time() - start_time < duration_seconds:
        info = get_redis_info()
        
        if info:
            clients = info['connected_clients']
            max_clients = info['max_clients']
            max_clients_seen = max(max_clients_seen, clients)
            
            # Calculate percentage usage
            if max_clients != 'unknown' and max_clients > 0:
                usage_percent = (clients / max_clients) * 100
                status = "🟢" if usage_percent < 50 else "🟡" if usage_percent < 80 else "🔴"
            else:
                usage_percent = 0
                status = "❓"
            
            logger.info(
                f"{status} Clients: {clients:3d}/{max_clients} ({usage_percent:5.1f}%) | "
                f"Memory: {info['used_memory_human']:>8s} | "
                f"Ops/sec: {info['instantaneous_ops_per_sec']:4d}"
            )
            
            # Alert if getting close to limit
            if max_clients != 'unknown' and usage_percent > 90:
                logger.warning(f"⚠️  WARNING: Redis client usage at {usage_percent:.1f}%!")
        else:
            logger.error("❌ Failed to get Redis info")
        
        time.sleep(interval_seconds)
    
    logger.info("=" * 80)
    logger.info(f"✅ Monitoring complete. Max clients seen: {max_clients_seen}")

def test_connection_pool():
    """Test the Redis connection pool functionality"""
    logger.info("🧪 Testing Redis connection pool...")
    
    # Test multiple connections
    connections = []
    try:
        for i in range(10):
            client = get_redis_client()
            if client:
                client.ping()
                connections.append(client)
                logger.info(f"✅ Connection {i+1}: OK")
            else:
                logger.error(f"❌ Connection {i+1}: Failed")
        
        logger.info(f"📊 Successfully created {len(connections)} connections")
        
        # Test that they're using the same pool
        if len(connections) > 1:
            pool1 = connections[0].connection_pool
            pool2 = connections[1].connection_pool
            if pool1 is pool2:
                logger.info("✅ Connections are sharing the same pool")
            else:
                logger.warning("⚠️  Connections are NOT sharing the same pool")
        
    except Exception as e:
        logger.error(f"❌ Error testing connection pool: {e}")
    
    logger.info("🧪 Connection pool test complete")

if __name__ == "__main__":
    print("Redis Connection Monitor")
    print("=" * 40)
    
    # Test connection pool first
    test_connection_pool()
    print()
    
    # Monitor connections
    try:
        monitor_connections(duration_seconds=30, interval_seconds=2)
    except KeyboardInterrupt:
        logger.info("\n🛑 Monitoring stopped by user")
    except Exception as e:
        logger.error(f"❌ Monitoring error: {e}")

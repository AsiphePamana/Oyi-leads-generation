"""
Redis Connection Pool Manager
Provides singleton Redis clients with connection pooling to prevent max clients errors
"""
import redis
import logging
from typing import Optional
from app.core.config import settings

logger = logging.getLogger(__name__)

class RedisManager:
    """Singleton Redis connection manager with connection pooling"""
    
    _instance: Optional['RedisManager'] = None
    _redis_pool: Optional[redis.ConnectionPool] = None
    _redis_client: Optional[redis.Redis] = None
    
    def __new__(cls) -> 'RedisManager':
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not hasattr(self, '_initialized'):
            self._initialize_pool()
            self._initialized = True
    
    def _initialize_pool(self):
        """Initialize Redis connection pool"""
        try:
            # Create connection pool with limited connections
            self._redis_pool = redis.ConnectionPool.from_url(
                settings.REDIS_URL,
                max_connections=settings.REDIS_MAX_CONNECTIONS,  # Use configurable limit
                retry_on_timeout=True,
                socket_keepalive=True,
                socket_keepalive_options={},
                socket_timeout=20,  # 20 seconds as recommended
                health_check_interval=30,
                decode_responses=True
            )
            
            # Create Redis client using the pool
            self._redis_client = redis.Redis(
                connection_pool=self._redis_pool,
                decode_responses=True
            )
            
            # Test connection
            self._redis_client.ping()
            logger.info("✅ Redis connection pool initialized successfully")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize Redis connection pool: {e}")
            self._redis_pool = None
            self._redis_client = None
    
    def get_client(self) -> Optional[redis.Redis]:
        """Get Redis client from connection pool"""
        if self._redis_client is None:
            logger.warning("⚠️  Redis client not available")
            return None
        
        # Log connection usage for monitoring
        if self._redis_pool:
            created_connections = getattr(self._redis_pool, '_created_connections', 0)
            max_connections = self._redis_pool.max_connections
            usage_percent = (created_connections / max_connections) * 100 if max_connections > 0 else 0
            
            if usage_percent > 80:
                logger.warning(f"⚠️  High Redis connection usage: {created_connections}/{max_connections} ({usage_percent:.1f}%)")
            elif usage_percent > 90:
                logger.error(f"🔴 Critical Redis connection usage: {created_connections}/{max_connections} ({usage_percent:.1f}%)")
        
        return self._redis_client
    
    def is_available(self) -> bool:
        """Check if Redis is available"""
        return self._redis_client is not None
    
    def close_pool(self):
        """Close the connection pool"""
        if self._redis_pool:
            self._redis_pool.disconnect()
            logger.info("🔒 Redis connection pool closed")

# Global Redis manager instance
redis_manager = RedisManager()

def get_redis_client() -> Optional[redis.Redis]:
    """Get Redis client from the global connection pool"""
    return redis_manager.get_client()

def is_redis_available() -> bool:
    """Check if Redis is available"""
    return redis_manager.is_available()

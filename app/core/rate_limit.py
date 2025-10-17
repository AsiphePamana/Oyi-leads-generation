"""
Simple rate limiting using in-memory storage
For production, use Redis-based rate limiting
"""

from fastapi import Request, HTTPException, status
from datetime import datetime, timedelta
from collections import defaultdict
from typing import Dict, Tuple
import asyncio

# In-memory storage: {ip_address: {endpoint: (count, reset_time)}}
rate_limit_storage: Dict[str, Dict[str, Tuple[int, datetime]]] = defaultdict(dict)

# Cleanup task to remove old entries
async def cleanup_rate_limits():
    """Periodically clean up expired rate limit entries"""
    while True:
        await asyncio.sleep(3600)  # Run every hour
        now = datetime.now()
        
        # Remove expired entries
        for ip in list(rate_limit_storage.keys()):
            for endpoint in list(rate_limit_storage[ip].keys()):
                count, reset_time = rate_limit_storage[ip][endpoint]
                if now > reset_time:
                    del rate_limit_storage[ip][endpoint]
            
            # Remove IP if no endpoints left
            if not rate_limit_storage[ip]:
                del rate_limit_storage[ip]


def check_rate_limit(
    request: Request,
    max_requests: int = 10,
    window_seconds: int = 3600
) -> None:
    """
    Check if request exceeds rate limit
    
    Args:
        request: FastAPI request object
        max_requests: Maximum number of requests allowed
        window_seconds: Time window in seconds
    
    Raises:
        HTTPException: If rate limit exceeded
    """
    # Get client IP
    client_ip = request.client.host if request.client else "unknown"
    endpoint = f"{request.method}:{request.url.path}"
    
    now = datetime.now()
    
    # Get current count and reset time
    if endpoint in rate_limit_storage[client_ip]:
        count, reset_time = rate_limit_storage[client_ip][endpoint]
        
        # Check if window has expired
        if now > reset_time:
            # Reset counter
            count = 0
            reset_time = now + timedelta(seconds=window_seconds)
    else:
        # First request
        count = 0
        reset_time = now + timedelta(seconds=window_seconds)
    
    # Increment counter
    count += 1
    
    # Check if limit exceeded
    if count > max_requests:
        retry_after = int((reset_time - now).total_seconds())
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Rate limit exceeded. Try again in {retry_after} seconds",
            headers={"Retry-After": str(retry_after)}
        )
    
    # Update storage
    rate_limit_storage[client_ip][endpoint] = (count, reset_time)


def rate_limit(max_requests: int = 10, window_seconds: int = 3600):
    """
    Decorator for rate limiting endpoints
    
    Usage:
        @router.post("/endpoint")
        async def my_endpoint(request: Request):
            rate_limit(max_requests=5, window_seconds=3600)(request)
            # ... rest of endpoint logic
    """
    def decorator(func):
        async def wrapper(request: Request, *args, **kwargs):
            check_rate_limit(request, max_requests, window_seconds)
            return await func(request, *args, **kwargs)
        return wrapper
    return decorator

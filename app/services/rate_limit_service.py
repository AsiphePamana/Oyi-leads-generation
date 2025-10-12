import redis
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
import json
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)


class RateLimitService:
    """Service for managing email sending rate limits"""
    
    def __init__(self):
        try:
            self.redis_client = redis.from_url(settings.REDIS_URL)
            # Test connection
            self.redis_client.ping()
        except Exception as e:
            logger.warning(f"Redis connection failed: {e}. Rate limiting will be disabled.")
            self.redis_client = None
    
    def _get_key(self, identifier: str, window: str) -> str:
        """Generate Redis key for rate limiting"""
        return f"rate_limit:{identifier}:{window}"
    
    def _get_window_start(self, window_type: str) -> datetime:
        """Get the start of the current time window"""
        now = datetime.utcnow()
        
        if window_type == "minute":
            return now.replace(second=0, microsecond=0)
        elif window_type == "hour":
            return now.replace(minute=0, second=0, microsecond=0)
        elif window_type == "day":
            return now.replace(hour=0, minute=0, second=0, microsecond=0)
        else:
            raise ValueError(f"Invalid window type: {window_type}")
    
    def check_rate_limit(
        self, 
        identifier: str, 
        limit_per_minute: Optional[int] = None,
        limit_per_hour: Optional[int] = None,
        limit_per_day: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Check if the identifier is within rate limits
        
        Args:
            identifier: Unique identifier (user_id, organization_id, etc.)
            limit_per_minute: Emails per minute limit
            limit_per_hour: Emails per hour limit
            limit_per_day: Emails per day limit
            
        Returns:
            Dict with allowed status and current usage
        """
        if not self.redis_client:
            return {"allowed": True, "reason": "Rate limiting disabled"}
        
        # Use default limits if not provided
        limit_per_minute = limit_per_minute or settings.EMAIL_RATE_LIMIT_PER_MINUTE
        limit_per_hour = limit_per_hour or settings.EMAIL_RATE_LIMIT_PER_HOUR
        limit_per_day = limit_per_day or settings.EMAIL_RATE_LIMIT_PER_DAY
        
        try:
            current_usage = self.get_current_usage(identifier)
            
            # Check each time window
            if current_usage["minute"] >= limit_per_minute:
                return {
                    "allowed": False,
                    "reason": "Minute limit exceeded",
                    "limit": limit_per_minute,
                    "current": current_usage["minute"],
                    "reset_at": self._get_window_start("minute") + timedelta(minutes=1)
                }
            
            if current_usage["hour"] >= limit_per_hour:
                return {
                    "allowed": False,
                    "reason": "Hour limit exceeded",
                    "limit": limit_per_hour,
                    "current": current_usage["hour"],
                    "reset_at": self._get_window_start("hour") + timedelta(hours=1)
                }
            
            if current_usage["day"] >= limit_per_day:
                return {
                    "allowed": False,
                    "reason": "Day limit exceeded",
                    "limit": limit_per_day,
                    "current": current_usage["day"],
                    "reset_at": self._get_window_start("day") + timedelta(days=1)
                }
            
            return {
                "allowed": True,
                "usage": current_usage,
                "limits": {
                    "minute": limit_per_minute,
                    "hour": limit_per_hour,
                    "day": limit_per_day
                }
            }
            
        except Exception as e:
            logger.error(f"Error checking rate limit for {identifier}: {e}")
            return {"allowed": True, "reason": "Rate limit check failed"}
    
    def increment_usage(self, identifier: str, count: int = 1) -> Dict[str, Any]:
        """
        Increment usage counter for the identifier
        
        Args:
            identifier: Unique identifier
            count: Number to increment by
            
        Returns:
            Dict with updated usage counts
        """
        if not self.redis_client:
            return {"success": True, "reason": "Rate limiting disabled"}
        
        try:
            pipe = self.redis_client.pipeline()
            
            # Increment counters for each time window
            for window in ["minute", "hour", "day"]:
                key = self._get_key(identifier, window)
                pipe.incr(key, count)
                
                # Set expiration based on window type
                if window == "minute":
                    pipe.expire(key, 120)  # 2 minutes
                elif window == "hour":
                    pipe.expire(key, 7200)  # 2 hours
                elif window == "day":
                    pipe.expire(key, 172800)  # 2 days
            
            results = pipe.execute()
            
            return {
                "success": True,
                "usage": {
                    "minute": results[0],
                    "hour": results[2],
                    "day": results[4]
                }
            }
            
        except Exception as e:
            logger.error(f"Error incrementing usage for {identifier}: {e}")
            return {"success": False, "error": str(e)}
    
    def get_current_usage(self, identifier: str) -> Dict[str, int]:
        """
        Get current usage for all time windows
        
        Args:
            identifier: Unique identifier
            
        Returns:
            Dict with usage counts for each window
        """
        if not self.redis_client:
            return {"minute": 0, "hour": 0, "day": 0}
        
        try:
            pipe = self.redis_client.pipeline()
            
            for window in ["minute", "hour", "day"]:
                key = self._get_key(identifier, window)
                pipe.get(key)
            
            results = pipe.execute()
            
            return {
                "minute": int(results[0] or 0),
                "hour": int(results[1] or 0),
                "day": int(results[2] or 0)
            }
            
        except Exception as e:
            logger.error(f"Error getting usage for {identifier}: {e}")
            return {"minute": 0, "hour": 0, "day": 0}
    
    def reset_usage(self, identifier: str, window: Optional[str] = None) -> Dict[str, Any]:
        """
        Reset usage counters for the identifier
        
        Args:
            identifier: Unique identifier
            window: Specific window to reset (minute/hour/day) or None for all
            
        Returns:
            Dict with reset status
        """
        if not self.redis_client:
            return {"success": True, "reason": "Rate limiting disabled"}
        
        try:
            if window:
                key = self._get_key(identifier, window)
                self.redis_client.delete(key)
                return {"success": True, "reset_window": window}
            else:
                # Reset all windows
                keys = [self._get_key(identifier, w) for w in ["minute", "hour", "day"]]
                self.redis_client.delete(*keys)
                return {"success": True, "reset_windows": ["minute", "hour", "day"]}
                
        except Exception as e:
            logger.error(f"Error resetting usage for {identifier}: {e}")
            return {"success": False, "error": str(e)}
    
    def get_organization_usage(self, organization_id: int) -> Dict[str, Any]:
        """
        Get email usage statistics for an organization
        
        Args:
            organization_id: Organization ID
            
        Returns:
            Dict with usage statistics
        """
        identifier = f"org_{organization_id}"
        usage = self.get_current_usage(identifier)
        
        return {
            "organization_id": organization_id,
            "current_usage": usage,
            "limits": {
                "minute": settings.EMAIL_RATE_LIMIT_PER_MINUTE,
                "hour": settings.EMAIL_RATE_LIMIT_PER_HOUR,
                "day": settings.EMAIL_RATE_LIMIT_PER_DAY
            },
            "remaining": {
                "minute": max(0, settings.EMAIL_RATE_LIMIT_PER_MINUTE - usage["minute"]),
                "hour": max(0, settings.EMAIL_RATE_LIMIT_PER_HOUR - usage["hour"]),
                "day": max(0, settings.EMAIL_RATE_LIMIT_PER_DAY - usage["day"])
            }
        }
    
    def get_user_usage(self, user_id: int) -> Dict[str, Any]:
        """
        Get email usage statistics for a user
        
        Args:
            user_id: User ID
            
        Returns:
            Dict with usage statistics
        """
        identifier = f"user_{user_id}"
        usage = self.get_current_usage(identifier)
        
        # Users typically have lower limits than organizations
        user_limits = {
            "minute": min(10, settings.EMAIL_RATE_LIMIT_PER_MINUTE),
            "hour": min(100, settings.EMAIL_RATE_LIMIT_PER_HOUR),
            "day": min(500, settings.EMAIL_RATE_LIMIT_PER_DAY)
        }
        
        return {
            "user_id": user_id,
            "current_usage": usage,
            "limits": user_limits,
            "remaining": {
                "minute": max(0, user_limits["minute"] - usage["minute"]),
                "hour": max(0, user_limits["hour"] - usage["hour"]),
                "day": max(0, user_limits["day"] - usage["day"])
            }
        }
    
    def check_campaign_rate_limit(self, campaign_id: int, email_count: int) -> Dict[str, Any]:
        """
        Check if a campaign can send the specified number of emails
        
        Args:
            campaign_id: Campaign ID
            email_count: Number of emails to send
            
        Returns:
            Dict with allowed status and recommendations
        """
        if not self.redis_client:
            return {"allowed": True, "reason": "Rate limiting disabled"}
        
        # For campaigns, we use a more lenient approach
        # Check if the batch can be sent within the hour limit
        identifier = f"campaign_{campaign_id}"
        usage = self.get_current_usage(identifier)
        
        # Campaign-specific limits (higher than individual user limits)
        campaign_limits = {
            "minute": settings.EMAIL_RATE_LIMIT_PER_MINUTE,
            "hour": settings.EMAIL_RATE_LIMIT_PER_HOUR,
            "day": settings.EMAIL_RATE_LIMIT_PER_DAY
        }
        
        # Check if adding email_count would exceed limits
        if usage["hour"] + email_count > campaign_limits["hour"]:
            return {
                "allowed": False,
                "reason": "Campaign would exceed hourly limit",
                "current_usage": usage["hour"],
                "requested": email_count,
                "limit": campaign_limits["hour"],
                "suggestion": "Reduce batch size or add delay"
            }
        
        if usage["day"] + email_count > campaign_limits["day"]:
            return {
                "allowed": False,
                "reason": "Campaign would exceed daily limit",
                "current_usage": usage["day"],
                "requested": email_count,
                "limit": campaign_limits["day"],
                "suggestion": "Schedule campaign for tomorrow"
            }
        
        return {
            "allowed": True,
            "usage": usage,
            "limits": campaign_limits,
            "after_send": {
                "hour": usage["hour"] + email_count,
                "day": usage["day"] + email_count
            }
        }


# Global rate limit service instance
rate_limit_service = RateLimitService()

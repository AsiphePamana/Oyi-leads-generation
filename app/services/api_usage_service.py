"""
API Usage Monitoring Service
Track and monitor API usage across all providers
"""

import logging
from typing import Dict, Any, Optional
from datetime import datetime, timezone, timedelta
from sqlalchemy.orm import Session

from app.models.api_usage import (
    APIUsageLog, APIQuota, APINotification, 
    APIProvider, UsageStatus
)

logger = logging.getLogger(__name__)


class APIUsageService:
    """Service for tracking and monitoring API usage"""
    
    def track_usage(
        self,
        db: Session,
        provider: APIProvider,
        credits_used: float = 0.0,
        requests_count: int = 1,
        success: bool = True,
        error_message: Optional[str] = None,
        organization_id: Optional[int] = None,
        user_id: Optional[int] = None
    ):
        """Track API usage"""
        try:
            # Log the usage
            usage_log = APIUsageLog(
                provider=provider,
                credits_used=credits_used,
                requests_count=requests_count,
                success=success,
                error_message=error_message,
                organization_id=organization_id,
                user_id=user_id
            )
            db.add(usage_log)
            
            # Update quota
            quota = db.query(APIQuota).filter(APIQuota.provider == provider).first()
            if quota:
                quota.current_month_usage += credits_used
                quota.current_day_usage += credits_used
                
                # Update status based on usage
                usage_pct = quota.get_usage_percentage()
                if usage_pct >= 100:
                    quota.status = UsageStatus.EXCEEDED
                elif usage_pct >= 90:
                    quota.status = UsageStatus.CRITICAL
                elif usage_pct >= 70:
                    quota.status = UsageStatus.WARNING
                else:
                    quota.status = UsageStatus.NORMAL
                
                # Check if notification needed
                if quota.should_notify():
                    self._create_notification(db, quota, usage_pct)
                    quota.last_notification_sent = datetime.now(timezone.utc)
            
            db.commit()
            
        except Exception as e:
            logger.error(f"Error tracking API usage: {str(e)}")
            db.rollback()
    
    def _create_notification(self, db: Session, quota: APIQuota, usage_pct: float):
        """Create usage notification"""
        try:
            # Determine notification type
            if usage_pct >= 100:
                notification_type = "exceeded"
                message = f"🚨 CRITICAL: {quota.provider.value} API quota exceeded! ({usage_pct:.1f}%)"
            elif usage_pct >= 90:
                notification_type = "critical"
                message = f"⚠️ WARNING: {quota.provider.value} API usage at {usage_pct:.1f}%. Upgrade needed soon!"
            else:
                notification_type = "warning"
                message = f"📊 NOTICE: {quota.provider.value} API usage at {usage_pct:.1f}%"
            
            notification = APINotification(
                provider=quota.provider,
                notification_type=notification_type,
                message=message,
                usage_percentage=usage_pct
            )
            db.add(notification)
            
            logger.warning(f"API Usage Alert: {message}")
            
        except Exception as e:
            logger.error(f"Error creating notification: {str(e)}")
    
    def get_usage_stats(self, db: Session, provider: Optional[APIProvider] = None) -> Dict[str, Any]:
        """Get usage statistics"""
        try:
            if provider:
                quotas = db.query(APIQuota).filter(APIQuota.provider == provider).all()
            else:
                quotas = db.query(APIQuota).all()
            
            stats = []
            for quota in quotas:
                usage_pct = quota.get_usage_percentage()
                stats.append({
                    "provider": quota.provider.value,
                    "monthly_limit": quota.monthly_limit,
                    "current_usage": quota.current_month_usage,
                    "usage_percentage": round(usage_pct, 2),
                    "status": quota.status.value,
                    "remaining": quota.monthly_limit - quota.current_month_usage if quota.monthly_limit else None,
                    "is_active": quota.is_active
                })
            
            return {
                "success": True,
                "stats": stats
            }
        
        except Exception as e:
            logger.error(f"Error getting usage stats: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_unread_notifications(self, db: Session) -> list:
        """Get unread notifications"""
        try:
            notifications = db.query(APINotification)\
                .filter(APINotification.is_read == False)\
                .order_by(APINotification.created_at.desc())\
                .all()
            
            return [notif.to_dict() for notif in notifications]
        
        except Exception as e:
            logger.error(f"Error getting notifications: {str(e)}")
            return []
    
    def mark_notification_read(self, db: Session, notification_id: int, user_id: int):
        """Mark notification as read"""
        try:
            notification = db.query(APINotification)\
                .filter(APINotification.id == notification_id)\
                .first()
            
            if notification:
                notification.is_read = True
                notification.read_at = datetime.now(timezone.utc)
                notification.read_by_user_id = user_id
                db.commit()
                return True
            
            return False
        
        except Exception as e:
            logger.error(f"Error marking notification read: {str(e)}")
            db.rollback()
            return False
    
    def initialize_quotas(self, db: Session, api_keys: Dict[str, str], limits: Dict[str, float]):
        """Initialize API quotas with keys and limits"""
        try:
            providers_config = {
                APIProvider.APIFY_GOOGLE_MAPS: {
                    "api_key": api_keys.get("apify_google_maps", ""),
                    "monthly_limit": limits.get("apify_google_maps", 100.0)
                },
                APIProvider.APIFY_LINKEDIN: {
                    "api_key": api_keys.get("apify_linkedin", ""),
                    "monthly_limit": limits.get("apify_linkedin", 100.0)
                },
                APIProvider.APIFY_FACEBOOK: {
                    "api_key": api_keys.get("apify_facebook", ""),
                    "monthly_limit": limits.get("apify_facebook", 100.0)
                },
                APIProvider.HUNTER_IO: {
                    "api_key": api_keys.get("hunter_io", ""),
                    "monthly_limit": limits.get("hunter_io", 500.0)
                }
            }
            
            for provider, config in providers_config.items():
                quota = db.query(APIQuota).filter(APIQuota.provider == provider).first()
                
                if not quota:
                    quota = APIQuota(
                        provider=provider,
                        api_key=config["api_key"],
                        monthly_limit=config["monthly_limit"],
                        next_reset_date=datetime.now(timezone.utc) + timedelta(days=30)
                    )
                    db.add(quota)
                else:
                    quota.api_key = config["api_key"]
                    quota.monthly_limit = config["monthly_limit"]
            
            db.commit()
            logger.info("API quotas initialized successfully")
            
        except Exception as e:
            logger.error(f"Error initializing quotas: {str(e)}")
            db.rollback()
    
    def reset_monthly_usage(self, db: Session):
        """Reset monthly usage (run on 1st of each month)"""
        try:
            quotas = db.query(APIQuota).all()
            
            for quota in quotas:
                quota.current_month_usage = 0.0
                quota.last_reset_date = datetime.now(timezone.utc)
                quota.next_reset_date = datetime.now(timezone.utc) + timedelta(days=30)
                quota.status = UsageStatus.NORMAL
            
            db.commit()
            logger.info("Monthly API usage reset completed")
            
        except Exception as e:
            logger.error(f"Error resetting monthly usage: {str(e)}")
            db.rollback()
    
    def check_quota_available(self, db: Session, provider: APIProvider, credits_needed: float = 1.0) -> bool:
        """Check if quota is available for request"""
        try:
            quota = db.query(APIQuota).filter(APIQuota.provider == provider).first()
            
            if not quota or not quota.is_active:
                return False
            
            if not quota.monthly_limit:
                return True  # No limit set
            
            remaining = quota.monthly_limit - quota.current_month_usage
            return remaining >= credits_needed
        
        except Exception as e:
            logger.error(f"Error checking quota: {str(e)}")
            return False


# Global instance
api_usage_service = APIUsageService()

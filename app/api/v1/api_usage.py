"""
API Usage Monitoring API (Super Admin Only)
Monitor and manage external API usage
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional
from pydantic import BaseModel

from app.core.database import get_db
from app.core.permissions import require_super_admin
from app.models.user import User
from app.models.api_usage import APIProvider, APIQuota
from app.services.api_usage_service import api_usage_service

router = APIRouter()


class UpdateQuotaRequest(BaseModel):
    """Update API quota"""
    monthly_limit: Optional[float] = None
    notify_at_percentage: Optional[int] = None
    is_active: Optional[bool] = None


class InitializeQuotasRequest(BaseModel):
    """Initialize API quotas"""
    apify_google_maps_key: str
    apify_linkedin_key: str
    apify_facebook_key: str
    hunter_io_key: str
    
    apify_google_maps_limit: float = 100.0
    apify_linkedin_limit: float = 100.0
    apify_facebook_limit: float = 100.0
    hunter_io_limit: float = 500.0


@router.get("/usage/stats")
async def get_usage_stats(
    provider: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """Get API usage statistics (Super Admin only)"""
    
    provider_enum = None
    if provider:
        try:
            provider_enum = APIProvider(provider)
        except ValueError:
            raise HTTPException(status_code=400, detail=f"Invalid provider: {provider}")
    
    result = api_usage_service.get_usage_stats(db, provider_enum)
    return result


@router.get("/usage/notifications")
async def get_notifications(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """Get unread API usage notifications (Super Admin only)"""
    
    notifications = api_usage_service.get_unread_notifications(db)
    
    return {
        "success": True,
        "notifications": notifications,
        "count": len(notifications)
    }


@router.post("/usage/notifications/{notification_id}/read")
async def mark_notification_read(
    notification_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """Mark notification as read (Super Admin only)"""
    
    success = api_usage_service.mark_notification_read(db, notification_id, current_user.id)
    
    if not success:
        raise HTTPException(status_code=404, detail="Notification not found")
    
    return {
        "success": True,
        "message": "Notification marked as read"
    }


@router.put("/usage/quotas/{provider}")
async def update_quota(
    provider: str,
    request: UpdateQuotaRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """Update API quota settings (Super Admin only)"""
    
    try:
        provider_enum = APIProvider(provider)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid provider: {provider}")
    
    quota = db.query(APIQuota).filter(APIQuota.provider == provider_enum).first()
    
    if not quota:
        raise HTTPException(status_code=404, detail="Quota not found")
    
    # Update fields
    if request.monthly_limit is not None:
        quota.monthly_limit = request.monthly_limit
    
    if request.notify_at_percentage is not None:
        if request.notify_at_percentage < 0 or request.notify_at_percentage > 100:
            raise HTTPException(status_code=400, detail="notify_at_percentage must be between 0 and 100")
        quota.notify_at_percentage = request.notify_at_percentage
    
    if request.is_active is not None:
        quota.is_active = request.is_active
    
    db.commit()
    db.refresh(quota)
    
    return {
        "success": True,
        "message": "Quota updated successfully",
        "quota": quota.to_dict()
    }


@router.post("/usage/initialize")
async def initialize_quotas(
    request: InitializeQuotasRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """Initialize API quotas with keys and limits (Super Admin only)"""
    
    api_keys = {
        "apify_google_maps": request.apify_google_maps_key,
        "apify_linkedin": request.apify_linkedin_key,
        "apify_facebook": request.apify_facebook_key,
        "hunter_io": request.hunter_io_key
    }
    
    limits = {
        "apify_google_maps": request.apify_google_maps_limit,
        "apify_linkedin": request.apify_linkedin_limit,
        "apify_facebook": request.apify_facebook_limit,
        "hunter_io": request.hunter_io_limit
    }
    
    api_usage_service.initialize_quotas(db, api_keys, limits)
    
    return {
        "success": True,
        "message": "API quotas initialized successfully"
    }


@router.post("/usage/reset-monthly")
async def reset_monthly_usage(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """Reset monthly usage counters (Super Admin only)"""
    
    api_usage_service.reset_monthly_usage(db)
    
    return {
        "success": True,
        "message": "Monthly usage reset successfully"
    }


@router.get("/usage/quotas")
async def list_quotas(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """List all API quotas (Super Admin only)"""
    
    quotas = db.query(APIQuota).all()
    
    return {
        "success": True,
        "quotas": [quota.to_dict() for quota in quotas],
        "count": len(quotas)
    }

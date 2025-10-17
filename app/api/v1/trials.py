"""
Trial Management API (Super Admin Only)
Manage trial periods and expirations
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.core.database import get_db
from app.core.permissions import require_super_admin
from app.models.user import User
from app.models.organization import Organization
from app.services.trial_service import trial_service

router = APIRouter()


class ExtendTrialRequest(BaseModel):
    """Extend trial request"""
    organization_id: int
    additional_days: int


@router.get("/trials/expiring")
async def get_expiring_trials(
    days: int = 3,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """Get organizations with trials expiring soon (Super Admin only)"""
    
    expiring_orgs = trial_service.get_expiring_trials(db, days)
    
    results = []
    for org in expiring_orgs:
        trial_info = trial_service.check_trial_expiration(db, org)
        results.append({
            "organization_id": org.id,
            "organization_name": org.name,
            "days_remaining": trial_info["days_remaining"],
            "trial_end_date": trial_info["trial_end_date"]
        })
    
    return {
        "success": True,
        "expiring_trials": results,
        "count": len(results)
    }


@router.get("/trials/organization/{organization_id}")
async def get_organization_trial_status(
    organization_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """Get trial status for specific organization (Super Admin only)"""
    
    organization = db.query(Organization).filter(Organization.id == organization_id).first()
    
    if not organization:
        raise HTTPException(status_code=404, detail="Organization not found")
    
    trial_info = trial_service.check_trial_expiration(db, organization)
    
    return {
        "success": True,
        "organization_id": organization.id,
        "organization_name": organization.name,
        "trial_info": trial_info
    }


@router.post("/trials/extend")
async def extend_trial(
    request: ExtendTrialRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """Extend trial period for organization (Super Admin only)"""
    
    if request.additional_days <= 0:
        raise HTTPException(status_code=400, detail="Additional days must be positive")
    
    if request.additional_days > 90:
        raise HTTPException(status_code=400, detail="Cannot extend trial by more than 90 days at once")
    
    result = trial_service.extend_trial(db, request.organization_id, request.additional_days)
    
    if not result.get("success"):
        raise HTTPException(status_code=400, detail=result.get("error"))
    
    return result


@router.post("/trials/check-all")
async def check_all_trials(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """Check all trials for expiration (Super Admin only)"""
    
    result = trial_service.check_all_trials(db)
    
    return result


@router.get("/trials/stats")
async def get_trial_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """Get trial statistics (Super Admin only)"""
    
    # Get all organizations with trials
    active_trials = db.query(Organization).filter(
        Organization.trial_end_date.isnot(None),
        Organization.is_trial_expired == False
    ).count()
    
    expired_trials = db.query(Organization).filter(
        Organization.is_trial_expired == True
    ).count()
    
    # Get expiring soon (3 days)
    expiring_soon = len(trial_service.get_expiring_trials(db, 3))
    
    return {
        "success": True,
        "stats": {
            "active_trials": active_trials,
            "expired_trials": expired_trials,
            "expiring_soon_3_days": expiring_soon
        }
    }

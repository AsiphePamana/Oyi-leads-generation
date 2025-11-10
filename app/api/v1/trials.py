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
    days: int = 30,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """Get organizations with trials expiring soon (Super Admin only)"""
    
    expiring_orgs = trial_service.get_expiring_trials(db, days)
    
    results = []
    for org in expiring_orgs:
        trial_info = trial_service.check_trial_expiration(db, org)
        results.append({
            "id": org.id,
            "name": org.name,
            "trial_start_date": org.trial_start_date.isoformat() if org.trial_start_date else None,
            "trial_end_date": org.trial_end_date.isoformat() if org.trial_end_date else None,
            "days_remaining": trial_info.get("days_remaining", 0),
            "is_trial_expired": org.is_trial_expired,
            "package_name": org.package.display_name if org.package else "Trial"
        })
    
    return {
        "success": True,
        "organizations": results,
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
    
    # Get expiring soon (30 days to match dashboard label)
    expiring_soon = len(trial_service.get_expiring_trials(db, 30))
    
    # Calculate conversion rate
    total_trials = db.query(Organization).filter(
        Organization.trial_start_date.isnot(None)
    ).count()
    
    # Converted = organizations that had trial and now have PAID (non-trial) package
    # This should include users who converted during OR after trial period
    from app.models.package import Package
    converted = db.query(Organization).filter(
        Organization.trial_start_date.isnot(None),
        Organization.package_id.isnot(None)
    ).join(
        Package, Organization.package_id == Package.id
    ).filter(
        Package.is_trial == False  # Only count paid packages, not trial packages
    ).count()
    
    conversion_rate = round((converted / total_trials * 100), 1) if total_trials > 0 else 0
    
    return {
        "success": True,
        "active_trials": active_trials,
        "expired_trials": expired_trials,
        "expiring_soon": expiring_soon,
        "total_conversions": converted,
        "conversion_rate": conversion_rate
    }


@router.get("/trials/active")
async def get_active_trials(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """Get list of all active trial organizations (Super Admin only)"""
    
    organizations = db.query(Organization).filter(
        Organization.trial_end_date.isnot(None),
        Organization.is_trial_expired == False
    ).all()
    
    results = []
    for org in organizations:
        trial_info = trial_service.check_trial_expiration(db, org)
        results.append({
            "id": org.id,
            "name": org.name,
            "trial_start_date": org.trial_start_date.isoformat() if org.trial_start_date else None,
            "trial_end_date": org.trial_end_date.isoformat() if org.trial_end_date else None,
            "days_remaining": trial_info.get("days_remaining", 0),
            "is_trial_expired": org.is_trial_expired,
            "package_name": org.package.display_name if org.package else "Trial"
        })
    
    return {
        "success": True,
        "organizations": results,
        "count": len(results)
    }


@router.get("/trials/expired")
async def get_expired_trials(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """Get list of expired trial organizations (Super Admin only)"""
    
    organizations = db.query(Organization).filter(
        Organization.is_trial_expired == True
    ).order_by(Organization.trial_end_date.desc()).all()
    
    results = []
    for org in organizations:
        trial_info = trial_service.check_trial_expiration(db, org)
        results.append({
            "id": org.id,
            "name": org.name,
            "trial_start_date": org.trial_start_date.isoformat() if org.trial_start_date else None,
            "trial_end_date": org.trial_end_date.isoformat() if org.trial_end_date else None,
            "days_remaining": trial_info.get("days_remaining", 0),
            "is_trial_expired": org.is_trial_expired,
            "package_name": org.package.display_name if org.package else "Expired"
        })
    
    return {
        "success": True,
        "organizations": results,
        "count": len(results)
    }


@router.post("/trials/extend/{org_id}")
async def extend_trial_by_id(
    org_id: int,
    extension_days: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """Extend trial period for organization by ID (Super Admin only)"""
    
    if extension_days <= 0:
        raise HTTPException(status_code=400, detail="Extension days must be positive")
    
    if extension_days > 90:
        raise HTTPException(status_code=400, detail="Cannot extend trial by more than 90 days at once")
    
    result = trial_service.extend_trial(db, org_id, extension_days)
    
    if not result.get("success"):
        raise HTTPException(status_code=400, detail=result.get("error"))
    
    return {
        "success": True,
        "message": f"Trial extended by {extension_days} days",
        "organization_id": org_id,
        "new_end_date": result.get("new_end_date")
    }

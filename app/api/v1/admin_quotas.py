"""
Admin Quota Monitoring - Super Admin endpoints for monitoring all organizations' quotas
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app.core.database import get_db
from app.core.security import get_current_user
from app.core.permissions import require_super_admin
from app.models.user import User
from app.models.organization import Organization
from app.models.package import Package
from app.services.quota_service import QuotaService

router = APIRouter()


@router.get("/organizations/quotas")
async def get_all_organizations_quotas(
    exceeded_only: bool = Query(False, description="Show only organizations that exceeded quotas"),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """
    Get quota information for all organizations (Super Admin only)
    
    This endpoint allows super admins to monitor quota usage across all organizations
    and identify which ones have exceeded their limits.
    """
    organizations = db.query(Organization).filter(Organization.is_active == True).all()
    
    quota_service = QuotaService(db)
    results = []
    
    for org in organizations:
        # Get package info
        package = None
        if org.package_id:
            package = db.query(Package).filter(Package.id == org.package_id).first()
        
        # Get quota summary
        # We need a user from this org to check quotas
        from app.models.associations import UserOrganization
        user_org = db.query(UserOrganization).filter(
            UserOrganization.organization_id == org.id,
            UserOrganization.is_active == True
        ).first()
        
        if not user_org:
            continue
        
        user = db.query(User).filter(User.id == user_org.user_id).first()
        if not user:
            continue
        
        quota_summary = quota_service.get_quota_summary(user, org.id)
        
        # Check if any quota is exceeded
        has_exceeded = any(
            quota_info.get('exceeded', False) 
            for quota_info in quota_summary.get('quotas', {}).values()
        )
        
        # Skip if exceeded_only filter is on and org hasn't exceeded
        if exceeded_only and not has_exceeded:
            continue
        
        results.append({
            "organization_id": org.id,
            "organization_name": org.name,
            "package": quota_summary.get('package'),
            "quotas": quota_summary.get('quotas'),
            "has_exceeded_quotas": has_exceeded,
            "created_at": org.created_at.isoformat() if org.created_at else None
        })
    
    return {
        "total_organizations": len(results),
        "organizations": results
    }


@router.get("/organizations/{organization_id}/quota-details")
async def get_organization_quota_details(
    organization_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """
    Get detailed quota information for a specific organization (Super Admin only)
    """
    organization = db.query(Organization).filter(Organization.id == organization_id).first()
    if not organization:
        raise HTTPException(status_code=404, detail="Organization not found")
    
    # Get a user from this organization
    from app.models.associations import UserOrganization
    user_org = db.query(UserOrganization).filter(
        UserOrganization.organization_id == organization_id,
        UserOrganization.is_active == True
    ).first()
    
    if not user_org:
        raise HTTPException(status_code=404, detail="No active users in organization")
    
    user = db.query(User).filter(User.id == user_org.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    quota_service = QuotaService(db)
    quota_summary = quota_service.get_quota_summary(user, organization_id)
    
    # Get package details
    package = None
    if organization.package_id:
        package = db.query(Package).filter(Package.id == organization.package_id).first()
    
    return {
        "organization": {
            "id": organization.id,
            "name": organization.name,
            "description": organization.description,
            "is_active": organization.is_active,
            "created_at": organization.created_at.isoformat() if organization.created_at else None
        },
        "package": {
            "id": package.id if package else None,
            "name": package.name if package else None,
            "display_name": package.display_name if package else None,
            "is_trial": package.is_trial if package else None,
            "price": float(package.price) if package else None
        } if package else None,
        "quotas": quota_summary.get('quotas'),
        "features": quota_summary.get('features'),
        "usage_tracking": {
            "email_quota_used": organization.email_quota_used or 0,
            "lead_quota_used": organization.lead_quota_used or 0,
            "ai_quota_used": organization.ai_quota_used or 0,
            "scraping_quota_used": organization.scraping_quota_used or 0
        }
    }


@router.get("/quota-statistics")
async def get_quota_statistics(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """
    Get overall quota statistics across all organizations (Super Admin only)
    """
    organizations = db.query(Organization).filter(Organization.is_active == True).all()
    
    stats = {
        "total_organizations": len(organizations),
        "organizations_with_package": 0,
        "organizations_without_package": 0,
        "exceeded_quotas": {
            "campaigns": 0,
            "leads": 0,
            "emails": 0,
            "team_members": 0
        },
        "total_usage": {
            "campaigns": 0,
            "leads": 0,
            "emails": 0,
            "team_members": 0
        }
    }
    
    quota_service = QuotaService(db)
    
    for org in organizations:
        if org.package_id:
            stats["organizations_with_package"] += 1
        else:
            stats["organizations_without_package"] += 1
        
        # Get quota summary
        from app.models.associations import UserOrganization
        user_org = db.query(UserOrganization).filter(
            UserOrganization.organization_id == org.id,
            UserOrganization.is_active == True
        ).first()
        
        if not user_org:
            continue
        
        user = db.query(User).filter(User.id == user_org.user_id).first()
        if not user:
            continue
        
        quota_summary = quota_service.get_quota_summary(user, org.id)
        quotas = quota_summary.get('quotas', {})
        
        # Count exceeded quotas
        for quota_type in ['campaigns', 'leads', 'emails', 'team_members']:
            if quotas.get(quota_type, {}).get('exceeded', False):
                stats["exceeded_quotas"][quota_type] += 1
            
            # Add to total usage
            stats["total_usage"][quota_type] += quotas.get(quota_type, {}).get('current', 0)
    
    return stats

"""
Package Feature Flag Enforcement
Restricts access to features based on user's package
"""

from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session
from functools import wraps
from typing import Callable

from app.core.database import get_db
from app.core.security import get_current_user
from app.core.errors import raise_feature_unavailable
from app.models.user import User, UserRole
from app.models.package import Package
from app.models.organization import Organization
from app.models.associations import UserOrganization


def get_user_package(db: Session, user: User) -> Package:
    """
    Get the package for a user's organization
    
    Args:
        db: Database session
        user: Current user
    
    Returns:
        Package object or None
    """
    # Super Admin has access to all features
    if user.role == UserRole.SUPER_ADMIN:
        return None  # No restrictions
    
    # Get user's organization
    user_org = db.query(UserOrganization).filter(
        UserOrganization.user_id == user.id
    ).first()
    
    if not user_org:
        return None
    
    # Get organization's package
    org = db.query(Organization).filter(
        Organization.id == user_org.organization_id
    ).first()
    
    if not org or not org.package_id:
        return None
    
    # Get package
    package = db.query(Package).filter(
        Package.id == org.package_id
    ).first()
    
    return package


def check_feature_access(
    feature_category: str,
    feature_name: str,
    db: Session,
    user: User
) -> bool:
    """
    Check if user has access to a specific feature
    
    Args:
        feature_category: Category of feature (e.g., 'ai_features', 'scraping_platforms')
        feature_name: Name of the feature (e.g., 'email_generation', 'google_maps')
        db: Database session
        user: Current user
    
    Returns:
        True if user has access, False otherwise
    """
    # Super Admin always has access
    if user.role == UserRole.SUPER_ADMIN:
        return True
    
    package = get_user_package(db, user)
    
    # No package = no access (except Super Admin)
    if not package:
        return False
    
    # Check if feature exists in package
    if feature_category == 'ai_features':
        return package.ai_features.get(feature_name, False) if package.ai_features else False
    elif feature_category == 'scraping_platforms':
        return package.scraping_platforms.get(feature_name, False) if package.scraping_platforms else False
    elif feature_category == 'features':
        return package.features.get(feature_name, False) if package.features else False
    
    return False


def require_feature(feature_category: str, feature_name: str):
    """
    Decorator to require a specific feature for an endpoint
    
    Usage:
        @router.post("/ai/generate-email")
        @require_feature('ai_features', 'email_generation')
        async def generate_email(
            db: Session = Depends(get_db),
            current_user: User = Depends(get_current_user)
        ):
            # ... endpoint logic
    
    Args:
        feature_category: Category of feature
        feature_name: Name of the feature
    """
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(
            *args,
            db: Session = Depends(get_db),
            current_user: User = Depends(get_current_user),
            **kwargs
        ):
            # Check if user has access to feature
            has_access = check_feature_access(feature_category, feature_name, db, current_user)
            
            if not has_access:
                raise_feature_unavailable()
            
            # Call the original function
            return await func(*args, db=db, current_user=current_user, **kwargs)
        
        return wrapper
    return decorator


def require_quota(quota_type: str, amount: int = 1):
    """
    Decorator to check quota before allowing operation
    
    Usage:
        @router.post("/leads/generate")
        @require_quota('lead_generation', 100)
        async def generate_leads(
            db: Session = Depends(get_db),
            current_user: User = Depends(get_current_user)
        ):
            # ... endpoint logic
    
    Args:
        quota_type: Type of quota ('lead_generation', 'email_sending', etc.)
        amount: Amount to check
    """
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(
            *args,
            db: Session = Depends(get_db),
            current_user: User = Depends(get_current_user),
            **kwargs
        ):
            # Super Admin bypasses quotas
            if current_user.role == UserRole.SUPER_ADMIN:
                return await func(*args, db=db, current_user=current_user, **kwargs)
            
            # Get user's organization
            user_org = db.query(UserOrganization).filter(
                UserOrganization.user_id == current_user.id
            ).first()
            
            if not user_org:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="No organization found"
                )
            
            org = db.query(Organization).filter(
                Organization.id == user_org.organization_id
            ).first()
            
            if not org:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Organization not found"
                )
            
            # Check quota based on type
            if quota_type == 'lead_generation':
                used = org.leads_generated or 0
                limit = org.lead_generation_limit or 0
                
                if used + amount > limit:
                    raise HTTPException(
                        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                        detail=f"Lead generation quota exceeded. Used: {used}/{limit}"
                    )
            
            elif quota_type == 'email_sending':
                used = org.emails_sent or 0
                limit = org.email_sending_limit or 0
                
                if used + amount > limit:
                    raise HTTPException(
                        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                        detail=f"Email sending quota exceeded. Used: {used}/{limit}"
                    )
            
            # Call the original function
            return await func(*args, db=db, current_user=current_user, **kwargs)
        
        return wrapper
    return decorator


def check_team_member_limit(db: Session, organization_id: int) -> tuple[int, int, bool]:
    """
    Check if organization can add more team members
    
    Args:
        db: Database session
        organization_id: Organization ID
    
    Returns:
        Tuple of (current_count, limit, can_add_more)
    """
    org = db.query(Organization).filter(
        Organization.id == organization_id
    ).first()
    
    if not org or not org.package_id:
        return (0, 1, False)  # Default to 1 member limit
    
    package = db.query(Package).filter(
        Package.id == org.package_id
    ).first()
    
    if not package:
        return (0, 1, False)
    
    # Count current members
    current_count = db.query(UserOrganization).filter(
        UserOrganization.organization_id == organization_id
    ).count()
    
    limit = package.team_members_limit
    can_add_more = current_count < limit
    
    return (current_count, limit, can_add_more)

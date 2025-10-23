"""
Role-Based Access Control (RBAC) System
Enforces permissions based on user roles
"""

from functools import wraps
from fastapi import HTTPException, Depends, status
from sqlalchemy.orm import Session
from typing import List, Callable

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User, UserRole


def require_role(allowed_roles: List[UserRole]):
    """
    Decorator to require specific roles for an endpoint
    
    Usage:
        @router.get("/admin-only")
        @require_role([UserRole.SUPER_ADMIN, UserRole.ADMIN])
        async def admin_endpoint(current_user: User = Depends(get_current_user)):
            ...
    """
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, current_user: User = Depends(get_current_user), **kwargs):
            if current_user.role not in allowed_roles:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Access denied. Required roles: {[role.value for role in allowed_roles]}"
                )
            return await func(*args, current_user=current_user, **kwargs)
        return wrapper
    return decorator


def is_super_admin(user: User) -> bool:
    """Check if user is super admin"""
    return user.role == UserRole.SUPER_ADMIN


def is_admin(user: User) -> bool:
    """Check if user is admin or super admin"""
    return user.role in [UserRole.SUPER_ADMIN, UserRole.ADMIN]


def is_member(user: User) -> bool:
    """Check if user is member (any role)"""
    return user.role in [UserRole.SUPER_ADMIN, UserRole.ADMIN, UserRole.MEMBER]


def require_super_admin(current_user: User = Depends(get_current_user)):
    """Dependency to require super admin role"""
    if not is_super_admin(current_user):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Super admin access required"
        )
    return current_user


def require_admin(current_user: User = Depends(get_current_user)):
    """Dependency to require admin or super admin role"""
    if not is_admin(current_user):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return current_user


def can_manage_user(current_user: User, target_user: User) -> bool:
    """
    Check if current user can manage target user
    
    Rules:
    - Super admin can manage anyone
    - Admin can manage members in their organization
    - Admin cannot manage other admins or super admins
    - Members cannot manage anyone
    """
    if is_super_admin(current_user):
        return True
    
    if is_admin(current_user):
        # Admin can only manage members, not other admins
        if target_user.role != UserRole.MEMBER:
            return False
        
        # Check if they're in the same organization
        current_org_ids = [uo.organization_id for uo in current_user.user_organizations]
        target_org_ids = [uo.organization_id for uo in target_user.user_organizations]
        
        return bool(set(current_org_ids) & set(target_org_ids))
    
    return False


def can_view_user(current_user: User, target_user: User) -> bool:
    """
    Check if current user can view target user's information
    
    Rules:
    - Super admin can view anyone
    - Admin can view members in their organization
    - Members can only view themselves
    """
    if is_super_admin(current_user):
        return True
    
    if current_user.id == target_user.id:
        return True
    
    if is_admin(current_user):
        # Admin can view members in their organization
        current_org_ids = [uo.organization_id for uo in current_user.user_organizations]
        target_org_ids = [uo.organization_id for uo in target_user.user_organizations]
        
        return bool(set(current_org_ids) & set(target_org_ids))
    
    return False


def check_quota(user: User, quota_type: str, amount: int = 1) -> bool:
    """
    Check if user has quota remaining
    
    Args:
        user: User to check
        quota_type: 'leads' or 'emails'
        amount: Amount to check
    
    Returns:
        True if quota available, False otherwise
    """
    # Get user's organization
    if not user.user_organizations:
        return False
    
    org = user.user_organizations[0].organization
    
    if quota_type == 'leads':
        # Check lead generation quota
        used = org.leads_generated or 0
        limit = org.lead_generation_limit or 10000
        return (used + amount) <= limit
    
    elif quota_type == 'emails':
        # Check email sending quota
        used = org.emails_sent or 0
        limit = org.email_sending_limit or 50000
        return (used + amount) <= limit
    
    return False


def enforce_quota(quota_type: str, amount: int = 1):
    """
    Decorator to enforce quota limits
    
    Usage:
        @router.post("/generate-leads")
        @enforce_quota('leads', 100)
        async def generate_leads(current_user: User = Depends(get_current_user)):
            ...
    """
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, current_user: User = Depends(get_current_user), **kwargs):
            if not check_quota(current_user, quota_type, amount):
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail=f"{quota_type.capitalize()} quota exceeded"
                )
            return await func(*args, current_user=current_user, **kwargs)
        return wrapper
    return decorator


def filter_by_user_access(query, model, current_user: User, organization_id: int = None):
    """
    Filter query based on user role and data access
    
    Rules:
    - SUPER_ADMIN: Can see all data across all organizations
    - ADMIN: Can see all data within their organization(s)
    - MEMBER: Can only see their own data (created_by_id = user.id)
    
    Args:
        query: SQLAlchemy query object
        model: Model class being queried (Campaign, Lead, etc.)
        current_user: Current authenticated user
        organization_id: Optional organization ID to filter by
    
    Returns:
        Filtered query
    """
    # Super admin can see everything
    if is_super_admin(current_user):
        if organization_id:
            query = query.filter(model.organization_id == organization_id)
        return query
    
    # Admin can see all data in their organization
    if is_admin(current_user):
        if organization_id:
            query = query.filter(model.organization_id == organization_id)
        else:
            # Filter by user's organizations
            org_ids = [uo.organization_id for uo in current_user.user_organizations]
            query = query.filter(model.organization_id.in_(org_ids))
        return query
    
    # Member can only see their own data
    if organization_id:
        query = query.filter(model.organization_id == organization_id)
    else:
        # Filter by user's organizations
        org_ids = [uo.organization_id for uo in current_user.user_organizations]
        query = query.filter(model.organization_id.in_(org_ids))
    
    # Filter by created_by_id
    if hasattr(model, 'created_by_id'):
        query = query.filter(model.created_by_id == current_user.id)
    
    return query

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_
from typing import List, Optional
from pydantic import BaseModel, EmailStr
from datetime import datetime, timedelta, timezone

from app.core.database import get_db
from app.core.permissions import require_super_admin
from app.models.user import User, UserRole
from app.models.organization import Organization
from app.models.lead import Lead
from app.models.campaign import Campaign
from app.models.email_send import EmailSend

router = APIRouter()


class UserApproval(BaseModel):
    """User approval/rejection"""
    user_id: int
    approved: bool
    reason: Optional[str] = None


class QuotaUpdate(BaseModel):
    """Update user/organization quotas"""
    organization_id: int
    lead_generation_limit: Optional[int] = None
    email_sending_limit: Optional[int] = None


class BulkQuotaUpdate(BaseModel):
    """Bulk quota update"""
    updates: List[QuotaUpdate]


@router.get("/dashboard/stats")
async def get_system_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """Get system-wide statistics for super admin dashboard"""
    
    try:
        # User statistics
        total_users = db.query(User).count()
        super_admins = db.query(User).filter(User.role == UserRole.SUPER_ADMIN).count()
        admins = db.query(User).filter(User.role == UserRole.ADMIN).count()
        members = db.query(User).filter(User.role == UserRole.MEMBER).count()
        active_users = db.query(User).filter(User.is_active == True).count()
        pending_verification = db.query(User).filter(User.is_email_verified == False).count()
        
        # Organization statistics
        total_organizations = db.query(Organization).count()
        active_organizations = db.query(Organization).filter(Organization.is_active == True).count()
        
        # Lead statistics
        total_leads = db.query(Lead).count()
        leads_this_month = db.query(Lead).filter(
            Lead.created_at >= datetime.now(timezone.utc) - timedelta(days=30)
        ).count()
        
        # Campaign statistics
        total_campaigns = 0
        active_campaigns = 0
        try:
            total_campaigns = db.query(Campaign).count()
            # Try to get active campaigns (may fail if status column doesn't exist)
            try:
                active_campaigns = db.query(Campaign).filter(
                    Campaign.status.in_(['running', 'scheduled'])
                ).count()
            except Exception:
                # If status column doesn't exist, return 0
                active_campaigns = 0
        except Exception as e:
            print(f"Error getting campaign stats: {e}")
            db.rollback()
        
        # Email statistics
        total_emails_sent = 0
        emails_this_month = 0
        try:
            total_emails_sent = db.query(EmailSend).count()
            emails_this_month = db.query(EmailSend).filter(
                EmailSend.sent_at >= datetime.now(timezone.utc) - timedelta(days=30)
            ).count()
        except Exception as e:
            print(f"Error getting email stats: {e}")
            db.rollback()
        
        # Calculate growth
        last_month_users = 0
        try:
            last_month_users = db.query(User).filter(
                User.created_at >= datetime.now(timezone.utc) - timedelta(days=60),
                User.created_at < datetime.now(timezone.utc) - timedelta(days=30)
            ).count()
        except Exception as e:
            print(f"Error getting user growth: {e}")
            db.rollback()
        
        user_growth = ((total_users - last_month_users) / last_month_users * 100) if last_month_users > 0 else 0
        
        return {
            "users": {
                "total": total_users,
                "super_admins": super_admins,
                "admins": admins,
                "members": members,
                "active": active_users,
                "pending_verification": pending_verification,
                "growth_percentage": round(user_growth, 2)
            },
            "organizations": {
                "total": total_organizations,
                "active": active_organizations
            },
            "leads": {
                "total": total_leads,
                "this_month": leads_this_month
            },
            "campaigns": {
                "total": total_campaigns,
                "active": active_campaigns
            },
            "emails": {
                "total": total_emails_sent,
                "this_month": emails_this_month
            }
        }
    except Exception as e:
        db.rollback()
        print(f"Error in get_system_stats: {e}")
        raise HTTPException(status_code=500, detail=f"Error fetching dashboard stats: {str(e)}")


@router.get("/users")
async def list_all_users(
    role: Optional[UserRole] = None,
    is_active: Optional[bool] = None,
    is_verified: Optional[bool] = None,
    page: int = Query(1, ge=1),
    per_page: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """List all users in the system"""
    
    try:
        query = db.query(User)
        
        # Apply filters
        if role:
            query = query.filter(User.role == role)
        if is_active is not None:
            query = query.filter(User.is_active == is_active)
        if is_verified is not None:
            query = query.filter(User.is_email_verified == is_verified)
        
        # Get total count
        total = query.count()
        
        # Apply pagination
        offset = (page - 1) * per_page
        users = query.order_by(User.created_at.desc()).offset(offset).limit(per_page).all()
        
        # Format response
        users_data = []
        for user in users:
            try:
                # Get user's organizations - handle if relationship doesn't exist
                orgs = []
                if hasattr(user, 'user_organizations'):
                    orgs = [uo.organization for uo in user.user_organizations if uo.organization]
                
                # Get usage stats - with error handling
                leads_created = 0
                campaigns_created = 0
                try:
                    leads_created = db.query(func.count(Lead.id)).filter(Lead.created_by_id == user.id).scalar() or 0
                    campaigns_created = db.query(func.count(Campaign.id)).filter(Campaign.created_by_id == user.id).scalar() or 0
                except Exception:
                    pass  # If tables don't exist, just use 0
                
                users_data.append({
                    "id": user.id,
                    "email": user.email,
                    "first_name": user.first_name,
                    "last_name": user.last_name,
                    "role": user.role.value,
                    "is_active": user.is_active,
                    "is_email_verified": user.is_email_verified,
                    "created_at": user.created_at.isoformat() if user.created_at else None,
                    "organizations": [{"id": org.id, "name": org.name} for org in orgs],
                    "stats": {
                        "leads_created": leads_created,
                        "campaigns_created": campaigns_created
                    }
                })
            except Exception as e:
                # If individual user fails, log and continue
                print(f"Error processing user {user.id}: {str(e)}")
                continue
        
        return {
            "users": users_data,
            "total": total,
            "page": page,
            "per_page": per_page,
            "pages": (total + per_page - 1) // per_page
        }
    except Exception as e:
        print(f"Error in list_all_users: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error fetching users: {str(e)}")


@router.get("/users/pending-verification")
async def get_pending_users(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """Get users pending email verification"""
    
    pending_users = db.query(User).filter(
        User.is_email_verified == False,
        User.is_active == True
    ).order_by(User.created_at.desc()).all()
    
    return {
        "users": [
            {
                "id": user.id,
                "email": user.email,
                "first_name": user.first_name,
                "last_name": user.last_name,
                "role": user.role.value,
                "created_at": user.created_at.isoformat() if user.created_at else None
            }
            for user in pending_users
        ],
        "total": len(pending_users)
    }


@router.post("/users/{user_id}/approve")
async def approve_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """Approve a user (verify email)"""
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    user.is_email_verified = True
    user.is_active = True
    db.commit()
    
    # TODO: Send welcome email
    
    return {
        "success": True,
        "message": f"User {user.email} approved",
        "user_id": user_id
    }


@router.post("/users/{user_id}/reject")
async def reject_user(
    user_id: int,
    reason: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """Reject/deactivate a user"""
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Don't allow rejecting other super admins
    if user.role == UserRole.SUPER_ADMIN and user.id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="Cannot reject other super admins"
        )
    
    user.is_active = False
    db.commit()
    
    # TODO: Send rejection email with reason
    
    return {
        "success": True,
        "message": f"User {user.email} deactivated",
        "user_id": user_id,
        "reason": reason
    }


@router.delete("/users/{user_id}")
async def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """Permanently delete a user"""
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Don't allow deleting yourself
    if user.id == current_user.id:
        raise HTTPException(
            status_code=400,
            detail="Cannot delete your own account"
        )
    
    # Don't allow deleting other super admins
    if user.role == UserRole.SUPER_ADMIN:
        raise HTTPException(
            status_code=403,
            detail="Cannot delete super admin accounts"
        )
    
    # Store email for response
    email = user.email
    
    # Delete user (cascading will handle related records)
    db.delete(user)
    db.commit()
    
    return {
        "success": True,
        "message": f"User {email} permanently deleted",
        "user_id": user_id
    }


@router.get("/quotas")
async def get_all_quotas(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """Get quota information for all organizations"""
    
    try:
        organizations = db.query(Organization).all()
        
        quotas = []
        for org in organizations:
            try:
                # Get usage stats
                leads_count = db.query(Lead).filter(Lead.organization_id == org.id).count()
                
                # Email count with error handling
                emails_count = 0
                try:
                    emails_count = db.query(EmailSend).join(Campaign).filter(
                        Campaign.organization_id == org.id
                    ).count()
                except Exception:
                    # If join fails, just count emails directly
                    pass
                
                lead_limit = org.lead_generation_limit or 1000
                email_limit = org.email_sending_limit or 1000
                
                # Calculate percentages
                lead_usage_pct = round((leads_count / lead_limit) * 100, 2) if lead_limit > 0 else 0
                email_usage_pct = round((emails_count / email_limit) * 100, 2) if email_limit > 0 else 0
                
                # Determine status
                status = "Normal"
                if lead_usage_pct > 90 or email_usage_pct > 90:
                    status = "Exceeded"
                elif lead_usage_pct > 70 or email_usage_pct > 70:
                    status = "High Usage"
                
                quotas.append({
                    "organization_id": org.id,
                    "organization_name": org.name,
                    "lead_generation_limit": lead_limit,
                    "leads_generated": leads_count,
                    "lead_usage_percentage": lead_usage_pct,
                    "email_sending_limit": email_limit,
                    "emails_sent": emails_count,
                    "email_usage_percentage": email_usage_pct,
                    "status": status,
                    "is_active": org.is_active
                })
            except Exception as e:
                print(f"Error processing org {org.id}: {e}")
                continue
        
        return {"quotas": quotas, "total": len(quotas)}
    except Exception as e:
        db.rollback()
        print(f"Error in get_all_quotas: {e}")
        raise HTTPException(status_code=500, detail=f"Error fetching quotas: {str(e)}")


@router.put("/quotas/{organization_id}")
async def update_quota(
    organization_id: int,
    update: QuotaUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """Update quotas for an organization"""
    
    org = db.query(Organization).filter(Organization.id == organization_id).first()
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    
    if update.lead_generation_limit is not None:
        org.lead_generation_limit = update.lead_generation_limit
    
    if update.email_sending_limit is not None:
        org.email_sending_limit = update.email_sending_limit
    
    db.commit()
    
    return {
        "success": True,
        "message": f"Quotas updated for {org.name}",
        "organization_id": organization_id,
        "lead_generation_limit": org.lead_generation_limit,
        "email_sending_limit": org.email_sending_limit
    }


@router.post("/quotas/bulk-update")
async def bulk_update_quotas(
    updates: BulkQuotaUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """Bulk update quotas for multiple organizations"""
    
    results = []
    
    for update in updates.updates:
        org = db.query(Organization).filter(Organization.id == update.organization_id).first()
        if not org:
            results.append({
                "organization_id": update.organization_id,
                "success": False,
                "error": "Organization not found"
            })
            continue
        
        if update.lead_generation_limit is not None:
            org.lead_generation_limit = update.lead_generation_limit
        
        if update.email_sending_limit is not None:
            org.email_sending_limit = update.email_sending_limit
        
        results.append({
            "organization_id": update.organization_id,
            "success": True,
            "message": f"Quotas updated for {org.name}"
        })
    
    db.commit()
    
    return {
        "success": True,
        "results": results,
        "total_updated": len([r for r in results if r["success"]])
    }


@router.get("/api-usage")
async def get_api_usage(
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """Get API usage statistics"""
    
    # This would require API usage logging
    # For now, return placeholder data
    
    return {
        "period_days": days,
        "total_requests": 0,
        "by_endpoint": {},
        "by_user": {},
        "rate_limit_hits": 0,
        "error_rate": 0
    }


@router.get("/system-health")
async def get_system_health(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """Get system health metrics"""
    
    try:
        # Test database connection
        db.execute("SELECT 1")
        db_status = "healthy"
    except:
        db_status = "unhealthy"
    
    return {
        "status": "healthy" if db_status == "healthy" else "degraded",
        "database": db_status,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }


@router.get("/packages")
async def get_all_packages(
    include_inactive: bool = Query(False),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """Get all packages for super admin management"""
    from app.models.package import Package
    
    try:
        query = db.query(Package)
        
        if not include_inactive:
            query = query.filter(Package.is_active == True)
        
        packages = query.all()
        
        return {
            "packages": [pkg.to_dict() for pkg in packages],
            "total": len(packages)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching packages: {str(e)}")


@router.post("/packages")
async def create_package(
    package_data: dict,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """Create a new package"""
    from app.models.package import Package
    
    try:
        new_package = Package(
            name=package_data.get("name"),
            display_name=package_data.get("display_name"),
            description=package_data.get("description"),
            price_monthly=package_data.get("price_monthly", 0),
            price_yearly=package_data.get("price_yearly", 0),
            is_trial=package_data.get("is_trial", False),
            trial_duration_days=package_data.get("trial_duration_days", 14),
            scraping_platforms=package_data.get("scraping_platforms", {}),
            quotas=package_data.get("quotas", {}),
            ai_features=package_data.get("ai_features", {}),
            advanced_features=package_data.get("advanced_features", {}),
            is_active=package_data.get("is_active", True)
        )
        
        db.add(new_package)
        db.commit()
        db.refresh(new_package)
        
        return {
            "message": "Package created successfully",
            "package": {
                "id": new_package.id,
                "name": new_package.name,
                "display_name": new_package.display_name
            }
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error creating package: {str(e)}")


@router.put("/packages/{package_id}")
async def update_package(
    package_id: int,
    package_data: dict,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """Update an existing package"""
    from app.models.package import Package
    
    try:
        package = db.query(Package).filter(Package.id == package_id).first()
        
        if not package:
            raise HTTPException(status_code=404, detail="Package not found")
        
        # Update fields
        for key, value in package_data.items():
            if hasattr(package, key):
                setattr(package, key, value)
        
        db.commit()
        db.refresh(package)
        
        return {
            "message": "Package updated successfully",
            "package": {
                "id": package.id,
                "name": package.name,
                "display_name": package.display_name
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error updating package: {str(e)}")


@router.delete("/packages/{package_id}")
async def delete_package(
    package_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """Delete (archive) a package"""
    from app.models.package import Package
    
    try:
        package = db.query(Package).filter(Package.id == package_id).first()
        
        if not package:
            raise HTTPException(status_code=404, detail="Package not found")
        
        # Soft delete by setting is_active to False
        package.is_active = False
        db.commit()
        
        return {
            "message": "Package archived successfully",
            "package_id": package_id
        }
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error deleting package: {str(e)}")
# Add these endpoints to app/api/v1/super_admin.py at the end of the file

@router.get("/super-admins")
async def get_super_admins(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """Get all super admin users"""
    try:
        super_admins = db.query(User).filter(User.role == UserRole.SUPER_ADMIN).all()
        
        return {
            "super_admins": [
                {
                    "id": admin.id,
                    "email": admin.email,
                    "first_name": admin.first_name,
                    "last_name": admin.last_name,
                    "is_active": admin.is_active,
                    "created_at": admin.created_at.isoformat() if admin.created_at else None,
                    "is_current_user": admin.id == current_user.id
                }
                for admin in super_admins
            ],
            "total": len(super_admins)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching super admins: {str(e)}")


@router.get("/super-admin-invitations")
async def get_super_admin_invitations(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """Get all super admin invitations"""
    # For now, return empty list since we don't have an invitations table
    # You can implement this later with a proper invitations table
    return {
        "invitations": [],
        "total": 0
    }


@router.post("/invite-super-admin")
async def invite_super_admin(
    invite_data: dict,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """Invite a new super admin"""
    from app.core.security import get_password_hash
    import secrets
    
    try:
        email = invite_data.get("email")
        first_name = invite_data.get("first_name")
        last_name = invite_data.get("last_name")
        
        # Check if user already exists
        existing_user = db.query(User).filter(User.email == email).first()
        
        if existing_user:
            if existing_user.role == UserRole.SUPER_ADMIN:
                raise HTTPException(status_code=400, detail="User is already a super admin")
            
            # Promote existing user to super admin
            existing_user.role = UserRole.SUPER_ADMIN
            existing_user.is_active = True
            existing_user.is_email_verified = True
            db.commit()
            
            return {
                "message": f"User {email} promoted to super admin",
                "user_id": existing_user.id
            }
        
        # Create new super admin user with temporary password
        temp_password = secrets.token_urlsafe(16)
        
        new_admin = User(
            email=email,
            password_hash=get_password_hash(temp_password),
            first_name=first_name,
            last_name=last_name,
            company_name="SICS Digital Agency",
            role=UserRole.SUPER_ADMIN,
            is_active=True,
            is_email_verified=True
        )
        
        db.add(new_admin)
        db.commit()
        db.refresh(new_admin)
        
        # TODO: Send email with temporary password
        # For now, return the temp password (in production, send via email)
        
        return {
            "message": f"Super admin created successfully",
            "user_id": new_admin.id,
            "email": email,
            "temporary_password": temp_password,
            "note": "Please send this password to the user securely"
        }
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error inviting super admin: {str(e)}")


@router.post("/revoke-super-admin")
async def revoke_super_admin(
    revoke_data: dict,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """Revoke super admin access"""
    try:
        user_id = revoke_data.get("user_id")
        
        # Prevent self-revocation
        if user_id == current_user.id:
            raise HTTPException(status_code=400, detail="Cannot revoke your own super admin access")
        
        user = db.query(User).filter(User.id == user_id).first()
        
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        if user.role != UserRole.SUPER_ADMIN:
            raise HTTPException(status_code=400, detail="User is not a super admin")
        
        # Demote to regular member
        user.role = UserRole.MEMBER
        db.commit()
        
        return {
            "message": f"Super admin access revoked for {user.email}",
            "user_id": user_id
        }
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error revoking super admin: {str(e)}")


@router.delete("/cancel-invitation/{invitation_id}")
async def cancel_invitation(
    invitation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """Cancel a super admin invitation"""
    # For now, return success since we don't have invitations table
    # Implement this later when you add invitations table
    return {
        "message": "Invitation cancelled successfully",
        "invitation_id": invitation_id
    }

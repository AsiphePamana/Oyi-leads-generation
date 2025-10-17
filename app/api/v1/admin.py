from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from pydantic import BaseModel, EmailStr
from datetime import datetime, timedelta, timezone

from app.core.database import get_db
from app.core.permissions import require_admin, can_manage_user
from app.models.user import User, UserRole
from app.models.organization import Organization
from app.models.associations import UserOrganization
from app.models.lead import Lead
from app.models.campaign import Campaign
from app.models.email_send import EmailSend

router = APIRouter()


class MemberQuotaUpdate(BaseModel):
    """Update member quotas"""
    user_id: int
    lead_quota: Optional[int] = None
    email_quota: Optional[int] = None


@router.get("/dashboard/stats")
async def get_admin_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Get admin dashboard statistics"""
    
    # Get admin's organization
    if not current_user.user_organizations:
        raise HTTPException(status_code=400, detail="No organization found")
    
    org_id = current_user.user_organizations[0].organization_id
    
    # Team member statistics
    team_members = db.query(User).join(UserOrganization).filter(
        UserOrganization.organization_id == org_id,
        User.role == UserRole.MEMBER
    ).all()
    
    total_members = len(team_members)
    active_members = len([m for m in team_members if m.is_active])
    
    # Lead statistics
    total_leads = db.query(Lead).filter(Lead.organization_id == org_id).count()
    leads_this_month = db.query(Lead).filter(
        Lead.organization_id == org_id,
        Lead.created_at >= datetime.now(timezone.utc) - timedelta(days=30)
    ).count()
    
    # Campaign statistics
    total_campaigns = db.query(Campaign).filter(
        Campaign.organization_id == org_id
    ).count()
    active_campaigns = db.query(Campaign).filter(
        Campaign.organization_id == org_id,
        Campaign.status.in_(['running', 'scheduled'])
    ).count()
    
    # Email statistics
    total_emails = db.query(EmailSend).join(Campaign).filter(
        Campaign.organization_id == org_id
    ).count()
    emails_this_month = db.query(EmailSend).join(Campaign).filter(
        Campaign.organization_id == org_id,
        EmailSend.sent_at >= datetime.now(timezone.utc) - timedelta(days=30)
    ).count()
    
    # Quota usage
    org = db.query(Organization).filter(Organization.id == org_id).first()
    
    return {
        "team": {
            "total_members": total_members,
            "active_members": active_members
        },
        "leads": {
            "total": total_leads,
            "this_month": leads_this_month,
            "quota": org.lead_generation_limit or 10000,
            "usage_percentage": (total_leads / (org.lead_generation_limit or 10000)) * 100
        },
        "campaigns": {
            "total": total_campaigns,
            "active": active_campaigns
        },
        "emails": {
            "total": total_emails,
            "this_month": emails_this_month,
            "quota": org.email_sending_limit or 50000,
            "usage_percentage": (total_emails / (org.email_sending_limit or 50000)) * 100
        }
    }


@router.get("/team/members")
async def list_team_members(
    is_active: Optional[bool] = None,
    page: int = Query(1, ge=1),
    per_page: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """List team members"""
    
    # Get admin's organization
    if not current_user.user_organizations:
        raise HTTPException(status_code=400, detail="No organization found")
    
    org_id = current_user.user_organizations[0].organization_id
    
    # Query team members
    query = db.query(User).join(UserOrganization).filter(
        UserOrganization.organization_id == org_id,
        User.role == UserRole.MEMBER  # Only show members, not other admins
    )
    
    if is_active is not None:
        query = query.filter(User.is_active == is_active)
    
    total = query.count()
    
    # Apply pagination
    offset = (page - 1) * per_page
    members = query.order_by(User.created_at.desc()).offset(offset).limit(per_page).all()
    
    # Format response with stats
    members_data = []
    for member in members:
        # Get member's usage stats
        leads_created = db.query(Lead).filter(
            Lead.created_by_id == member.id,
            Lead.organization_id == org_id
        ).count()
        
        campaigns_created = db.query(Campaign).filter(
            Campaign.created_by_id == member.id,
            Campaign.organization_id == org_id
        ).count()
        
        emails_sent = db.query(EmailSend).join(Campaign).filter(
            Campaign.created_by_id == member.id,
            Campaign.organization_id == org_id
        ).count()
        
        members_data.append({
            "id": member.id,
            "email": member.email,
            "first_name": member.first_name,
            "last_name": member.last_name,
            "is_active": member.is_active,
            "created_at": member.created_at.isoformat() if member.created_at else None,
            "stats": {
                "leads_created": leads_created,
                "campaigns_created": campaigns_created,
                "emails_sent": emails_sent
            }
        })
    
    return {
        "members": members_data,
        "total": total,
        "page": page,
        "per_page": per_page,
        "pages": (total + per_page - 1) // per_page
    }


@router.get("/team/members/{member_id}")
async def get_member_details(
    member_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Get detailed information about a team member"""
    
    member = db.query(User).filter(User.id == member_id).first()
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")
    
    # Check if admin can view this member
    if not can_manage_user(current_user, member):
        raise HTTPException(status_code=403, detail="Access denied")
    
    # Get organization
    org_id = current_user.user_organizations[0].organization_id
    
    # Get detailed stats
    leads_created = db.query(Lead).filter(
        Lead.created_by_id == member.id,
        Lead.organization_id == org_id
    ).count()
    
    campaigns_created = db.query(Campaign).filter(
        Campaign.created_by_id == member.id,
        Campaign.organization_id == org_id
    ).count()
    
    emails_sent = db.query(EmailSend).join(Campaign).filter(
        Campaign.created_by_id == member.id,
        Campaign.organization_id == org_id
    ).count()
    
    # Get recent activity
    recent_leads = db.query(Lead).filter(
        Lead.created_by_id == member.id,
        Lead.organization_id == org_id
    ).order_by(Lead.created_at.desc()).limit(10).all()
    
    recent_campaigns = db.query(Campaign).filter(
        Campaign.created_by_id == member.id,
        Campaign.organization_id == org_id
    ).order_by(Campaign.created_at.desc()).limit(10).all()
    
    return {
        "id": member.id,
        "email": member.email,
        "first_name": member.first_name,
        "last_name": member.last_name,
        "is_active": member.is_active,
        "created_at": member.created_at.isoformat() if member.created_at else None,
        "stats": {
            "leads_created": leads_created,
            "campaigns_created": campaigns_created,
            "emails_sent": emails_sent
        },
        "recent_activity": {
            "leads": [
                {
                    "id": lead.id,
                    "company": lead.company,
                    "created_at": lead.created_at.isoformat() if lead.created_at else None
                }
                for lead in recent_leads
            ],
            "campaigns": [
                {
                    "id": campaign.id,
                    "name": campaign.name,
                    "status": campaign.status.value,
                    "created_at": campaign.created_at.isoformat() if campaign.created_at else None
                }
                for campaign in recent_campaigns
            ]
        }
    }


@router.put("/team/members/{member_id}/status")
async def update_member_status(
    member_id: int,
    is_active: bool,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Activate or deactivate a team member"""
    
    member = db.query(User).filter(User.id == member_id).first()
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")
    
    # Check if admin can manage this member
    if not can_manage_user(current_user, member):
        raise HTTPException(status_code=403, detail="Access denied")
    
    member.is_active = is_active
    db.commit()
    
    return {
        "success": True,
        "message": f"Member {'activated' if is_active else 'deactivated'}",
        "member_id": member_id,
        "is_active": is_active
    }


@router.delete("/team/members/{member_id}")
async def remove_team_member(
    member_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Remove a team member from the organization"""
    
    member = db.query(User).filter(User.id == member_id).first()
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")
    
    # Check if admin can manage this member
    if not can_manage_user(current_user, member):
        raise HTTPException(status_code=403, detail="Access denied")
    
    # Get organization
    org_id = current_user.user_organizations[0].organization_id
    
    # Remove from organization (don't delete user, just remove association)
    user_org = db.query(UserOrganization).filter(
        UserOrganization.user_id == member_id,
        UserOrganization.organization_id == org_id
    ).first()
    
    if user_org:
        db.delete(user_org)
        db.commit()
    
    return {
        "success": True,
        "message": "Member removed from organization",
        "member_id": member_id
    }


@router.get("/team/activity")
async def get_team_activity(
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Get team activity logs"""
    
    # Get organization
    if not current_user.user_organizations:
        raise HTTPException(status_code=400, detail="No organization found")
    
    org_id = current_user.user_organizations[0].organization_id
    
    # Get activity from last N days
    since = datetime.now(timezone.utc) - timedelta(days=days)
    
    # Leads created
    leads_activity = db.query(
        User.id,
        User.email,
        func.count(Lead.id).label('count')
    ).join(Lead, Lead.created_by_id == User.id).filter(
        Lead.organization_id == org_id,
        Lead.created_at >= since
    ).group_by(User.id, User.email).all()
    
    # Campaigns created
    campaigns_activity = db.query(
        User.id,
        User.email,
        func.count(Campaign.id).label('count')
    ).join(Campaign, Campaign.created_by_id == User.id).filter(
        Campaign.organization_id == org_id,
        Campaign.created_at >= since
    ).group_by(User.id, User.email).all()
    
    return {
        "period_days": days,
        "leads_created": [
            {"user_id": row.id, "email": row.email, "count": row.count}
            for row in leads_activity
        ],
        "campaigns_created": [
            {"user_id": row.id, "email": row.email, "count": row.count}
            for row in campaigns_activity
        ]
    }

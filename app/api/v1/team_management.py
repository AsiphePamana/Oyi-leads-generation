"""
Team Management API
Handles team member invitations with package-based limits
"""

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional, List
from pydantic import BaseModel, EmailStr
from datetime import datetime, timezone, timedelta
import secrets
import csv
import io
from io import StringIO, BytesIO

from app.core.database import get_db
from app.core.permissions import get_current_user
from app.core.email import email_service
from app.models.user import User, UserRole
from app.models.organization import Organization
from app.models.associations import UserOrganization, OrganizationRole
from app.models.invitation import Invitation, InvitationType, InvitationStatus
from app.models.package import Package
import re

router = APIRouter()


class TeamMemberInviteRequest(BaseModel):
    """Request to invite a team member"""
    email: EmailStr
    organization_id: int
    first_name: str  # Made required
    last_name: str   # Made required
    message: Optional[str] = None
    
    @classmethod
    def validate_email_format(cls, email: str) -> bool:
        """Additional email validation"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None


class TeamMemberStats(BaseModel):
    """Team member statistics for an organization"""
    organization_id: int
    organization_name: str
    current_team_members: int
    team_members_limit: int
    remaining_slots: int
    package_name: str
    can_add_more: bool


@router.get("/organizations/{organization_id}/team-stats")
async def get_team_stats(
    organization_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get team member statistics for an organization
    Shows current count, limit, and remaining slots
    """
    
    # Get organization
    org = db.query(Organization).filter(Organization.id == organization_id).first()
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    
    # Check if user has access to this organization
    user_org = db.query(UserOrganization).filter(
        UserOrganization.user_id == current_user.id,
        UserOrganization.organization_id == organization_id
    ).first()
    
    if not user_org and current_user.role != UserRole.SUPER_ADMIN:
        raise HTTPException(status_code=403, detail="Access denied")
    
    # Get package
    package = None
    team_members_limit = 1  # Default
    
    if org.package_id:
        package = db.query(Package).filter(Package.id == org.package_id).first()
        if package:
            team_members_limit = package.team_members_limit
    
    # Count current team members
    current_count = db.query(func.count(UserOrganization.id)).filter(
        UserOrganization.organization_id == organization_id
    ).scalar()
    
    remaining_slots = max(0, team_members_limit - current_count)
    
    return {
        "organization_id": org.id,
        "organization_name": org.name,
        "current_team_members": current_count,
        "team_members_limit": team_members_limit,
        "remaining_slots": remaining_slots,
        "package_name": package.display_name if package else "No Package",
        "can_add_more": remaining_slots > 0
    }


@router.post("/invite-team-member")
async def invite_team_member(
    request: TeamMemberInviteRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Invite a team member to an organization
    Enforces package-based team member limits
    Only Organization Owners and Admins can invite team members
    """
    
    # Get organization first
    org = db.query(Organization).filter(Organization.id == request.organization_id).first()
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    
    # Check if user is a member of this organization
    user_org = db.query(UserOrganization).filter(
        UserOrganization.user_id == current_user.id,
        UserOrganization.organization_id == request.organization_id,
        UserOrganization.is_active == True
    ).first()
    
    if not user_org:
        # Super Admins can bypass organization membership check
        if current_user.role != UserRole.SUPER_ADMIN:
            raise HTTPException(
                status_code=403,
                detail="You don't have access to this organization"
            )
    else:
        # Check if user is Owner or Admin of the organization
        if user_org.role not in [OrganizationRole.OWNER, OrganizationRole.ADMIN]:
            raise HTTPException(
                status_code=403,
                detail="Only organization owners and admins can invite team members. Your role: " + str(user_org.role)
            )
    
    # Get package and check team member limit
    team_members_limit = 1  # Default
    package_name = "No Package"
    
    if org.package_id:
        package = db.query(Package).filter(Package.id == org.package_id).first()
        if package:
            team_members_limit = package.team_members_limit
            package_name = package.display_name
    
    # Count current team members
    current_count = db.query(func.count(UserOrganization.id)).filter(
        UserOrganization.organization_id == request.organization_id
    ).scalar()
    
    # Check if limit reached
    if current_count >= team_members_limit:
        raise HTTPException(
            status_code=400,
            detail=f"Team member limit reached. Your {package_name} package allows {team_members_limit} team members. "
                   f"You currently have {current_count}. Please upgrade your package to add more team members."
        )
    
    # Check if user already exists
    existing_user = db.query(User).filter(User.email == request.email).first()
    
    if existing_user:
        # Check if already in organization
        existing_membership = db.query(UserOrganization).filter(
            UserOrganization.user_id == existing_user.id,
            UserOrganization.organization_id == request.organization_id
        ).first()
        
        if existing_membership:
            raise HTTPException(
                status_code=400,
                detail=f"User {request.email} is already a member of this organization"
            )
        
        # Add existing user to organization
        new_membership = UserOrganization(
            user_id=existing_user.id,
            organization_id=request.organization_id,
            role="member"
        )
        db.add(new_membership)
        db.commit()
        
        return {
            "success": True,
            "message": f"User {request.email} added to organization",
            "user_existed": True,
            "team_stats": {
                "current_members": current_count + 1,
                "limit": team_members_limit,
                "remaining_slots": team_members_limit - (current_count + 1)
            }
        }
    
    # Check if there's already a pending invitation
    pending_invite = db.query(Invitation).filter(
        Invitation.email == request.email,
        Invitation.organization_id == request.organization_id,
        Invitation.status == InvitationStatus.PENDING
    ).first()
    
    if pending_invite:
        raise HTTPException(
            status_code=400,
            detail=f"Pending invitation already exists for {request.email}"
        )
    
    # Generate invitation token
    token = secrets.token_urlsafe(32)
    expires_at = datetime.now(timezone.utc) + timedelta(days=7)
    
    # Create invitation
    invitation = Invitation(
        email=request.email,
        token=token,
        invitation_type=InvitationType.TEAM,
        invited_by_id=current_user.id,
        organization_id=request.organization_id,
        expires_at=expires_at,
        status=InvitationStatus.PENDING,
        extra_data={
            "first_name": request.first_name,
            "last_name": request.last_name,
            "message": request.message,
            "invited_by_email": current_user.email,
            "organization_name": org.name
        }
    )
    
    db.add(invitation)
    db.commit()
    db.refresh(invitation)
    
    # Generate invitation link
    base_url = "http://localhost:3000"  # TODO: Get from config
    invitation_link = f"{base_url}/accept-invite?token={token}"
    
    # Send invitation email
    email_sent = False
    email_error = None
    
    try:
        email_service.send_team_invitation(
            to_email=request.email,
            first_name=request.first_name or "there",
            invited_by_name=f"{current_user.first_name} {current_user.last_name}",
            organization_name=org.name,
            invitation_link=invitation_link,
            message=request.message
        )
        email_sent = True
    except Exception as e:
        # Log error but don't fail the request
        # The invitation is saved, they can resend later
        email_error = str(e)
        print(f"⚠️  Failed to send invitation email: {e}")
    
    return {
        "success": True,
        "message": f"Team member invitation sent to {request.email}",
        "invitation": {
            "id": invitation.id,
            "email": request.email,
            "token": token,
            "invitation_link": invitation_link,
            "expires_at": expires_at.isoformat(),
            "organization": org.name
        },
        "team_stats": {
            "current_members": current_count,
            "limit": team_members_limit,
            "remaining_slots": team_members_limit - current_count - 1  # -1 for pending invite
        },
        "email_sent": email_sent,
        "email_error": email_error
    }


@router.get("/organizations/{organization_id}/can-add-members")
async def can_add_team_members(
    organization_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Quick check if organization can add more team members
    Returns boolean and details
    """
    
    # Get organization
    org = db.query(Organization).filter(Organization.id == organization_id).first()
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    
    # Get package limit
    team_members_limit = 1
    package_name = "No Package"
    
    if org.package_id:
        package = db.query(Package).filter(Package.id == org.package_id).first()
        if package:
            team_members_limit = package.team_members_limit
            package_name = package.display_name
    
    # Count current members
    current_count = db.query(func.count(UserOrganization.id)).filter(
        UserOrganization.organization_id == organization_id
    ).scalar()
    
    can_add = current_count < team_members_limit
    
    return {
        "can_add_members": can_add,
        "current_members": current_count,
        "limit": team_members_limit,
        "remaining_slots": max(0, team_members_limit - current_count),
        "package_name": package_name,
        "message": f"You can add {max(0, team_members_limit - current_count)} more team members" if can_add 
                   else f"Team member limit reached. Upgrade your package to add more members."
    }


@router.get("/organizations/{organization_id}/members")
async def list_organization_members(
    organization_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    List all members of an organization
    """
    
    # Get organization
    org = db.query(Organization).filter(Organization.id == organization_id).first()
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    
    # Check if user has access to this organization
    user_org = db.query(UserOrganization).filter(
        UserOrganization.user_id == current_user.id,
        UserOrganization.organization_id == organization_id
    ).first()
    
    if not user_org and current_user.role != UserRole.SUPER_ADMIN:
        raise HTTPException(status_code=403, detail="Access denied")
    
    # Get all members
    members = db.query(User, UserOrganization).join(
        UserOrganization, User.id == UserOrganization.user_id
    ).filter(
        UserOrganization.organization_id == organization_id
    ).all()
    
    member_list = []
    for user, user_org in members:
        member_list.append({
            "id": user.id,
            "email": user.email,
            "first_name": user.first_name or "",
            "last_name": user.last_name or "",
            "role": user_org.role.value,
            "is_active": user_org.is_active,
            "created_at": user_org.joined_at.isoformat() if user_org.joined_at else None,
            "phone": user.phone or "",
            "company_name": user.company_name or ""
        })
    
    return {
        "members": member_list,
        "count": len(member_list),
        "organization": {
            "id": org.id,
            "name": org.name
        }
    }


@router.get("/organizations/{organization_id}/members/export")
async def export_team_members_csv(
    organization_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Export team members to CSV file
    """
    
    # Get organization
    org = db.query(Organization).filter(Organization.id == organization_id).first()
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    
    # Check if user has access to this organization
    user_org = db.query(UserOrganization).filter(
        UserOrganization.user_id == current_user.id,
        UserOrganization.organization_id == organization_id
    ).first()
    
    if not user_org and current_user.role != UserRole.SUPER_ADMIN:
        raise HTTPException(status_code=403, detail="Access denied")
    
    # Get all members
    members = db.query(User, UserOrganization).join(
        UserOrganization, User.id == UserOrganization.user_id
    ).filter(
        UserOrganization.organization_id == organization_id
    ).all()
    
    # Create CSV in memory
    output = StringIO()
    writer = csv.writer(output)
    
    # Write header
    writer.writerow([
        'ID', 'Email', 'First Name', 'Last Name', 'Role', 
        'Active', 'Joined Date', 'Phone', 'Company'
    ])
    
    # Write data
    for user, user_org in members:
        writer.writerow([
            user.id,
            user.email,
            user.first_name or '',
            user.last_name or '',
            user_org.role.value,
            'Yes' if user_org.is_active else 'No',
            user_org.joined_at.strftime('%Y-%m-%d') if user_org.joined_at else '',
            user.phone or '',
            user.company_name or ''
        ])
    
    # Prepare response
    output.seek(0)
    
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={
            "Content-Disposition": f"attachment; filename=team_members_{org.name.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d')}.csv"
        }
    )


class BulkInviteRequest(BaseModel):
    """Request to bulk invite team members"""
    organization_id: int
    members: List[dict]  # List of {email, first_name, last_name}


@router.post("/organizations/{organization_id}/members/import")
async def import_team_members_csv(
    organization_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Import team members from CSV file
    CSV format: Email, First Name, Last Name, Role (optional)
    """
    
    # Check if user is Admin or Super Admin
    if current_user.role not in [UserRole.ADMIN, UserRole.SUPER_ADMIN]:
        raise HTTPException(
            status_code=403,
            detail="Only Admins and Super Admins can import team members"
        )
    
    # Get organization
    org = db.query(Organization).filter(Organization.id == organization_id).first()
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    
    # Check if user has access to this organization
    if current_user.role != UserRole.SUPER_ADMIN:
        user_org = db.query(UserOrganization).filter(
            UserOrganization.user_id == current_user.id,
            UserOrganization.organization_id == organization_id
        ).first()
        
        if not user_org:
            raise HTTPException(
                status_code=403,
                detail="You don't have access to this organization"
            )
    
    # Validate file type
    if not file.filename.endswith('.csv'):
        raise HTTPException(
            status_code=400,
            detail="Only CSV files are supported"
        )
    
    # Get package limit
    team_members_limit = 1
    if org.package_id:
        package = db.query(Package).filter(Package.id == org.package_id).first()
        if package:
            team_members_limit = package.team_members_limit
    
    # Count current members
    current_count = db.query(func.count(UserOrganization.id)).filter(
        UserOrganization.organization_id == organization_id
    ).scalar()
    
    # Read CSV file
    try:
        contents = await file.read()
        csv_data = contents.decode('utf-8')
        csv_reader = csv.DictReader(io.StringIO(csv_data))
        
        results = {
            "success": [],
            "failed": [],
            "skipped": [],
            "total_processed": 0
        }
        
        for row in csv_reader:
            results["total_processed"] += 1
            
            # Check if we've reached the limit
            if current_count >= team_members_limit:
                results["failed"].append({
                    "email": row.get('Email', ''),
                    "reason": "Team member limit reached"
                })
                continue
            
            email = row.get('Email', '').strip().lower()
            first_name = row.get('First Name', '').strip()
            last_name = row.get('Last Name', '').strip()
            role = row.get('Role', 'member').strip().lower()
            
            # Validate email
            if not email or '@' not in email:
                results["failed"].append({
                    "email": email or "N/A",
                    "reason": "Invalid email address"
                })
                continue
            
            # Validate role
            if role not in ['owner', 'admin', 'member']:
                role = 'member'
            
            # Check if user already exists
            existing_user = db.query(User).filter(User.email == email).first()
            
            if existing_user:
                # Check if already in organization
                existing_membership = db.query(UserOrganization).filter(
                    UserOrganization.user_id == existing_user.id,
                    UserOrganization.organization_id == organization_id
                ).first()
                
                if existing_membership:
                    results["skipped"].append({
                        "email": email,
                        "reason": "Already a member"
                    })
                    continue
                
                # Add existing user to organization
                new_membership = UserOrganization(
                    user_id=existing_user.id,
                    organization_id=organization_id,
                    role=role
                )
                db.add(new_membership)
                current_count += 1
                
                results["success"].append({
                    "email": email,
                    "action": "Added existing user"
                })
            else:
                # Create invitation for new user
                token = secrets.token_urlsafe(32)
                expires_at = datetime.now(timezone.utc) + timedelta(days=7)
                
                invitation = Invitation(
                    email=email,
                    token=token,
                    invitation_type=InvitationType.TEAM,
                    invited_by_id=current_user.id,
                    organization_id=organization_id,
                    expires_at=expires_at,
                    status=InvitationStatus.PENDING,
                    extra_data={
                        "first_name": first_name,
                        "last_name": last_name,
                        "invited_by_email": current_user.email,
                        "organization_name": org.name,
                        "role": role
                    }
                )
                
                db.add(invitation)
                
                results["success"].append({
                    "email": email,
                    "action": "Invitation sent"
                })
        
        db.commit()
        
        return {
            "message": f"Import completed. {len(results['success'])} successful, {len(results['failed'])} failed, {len(results['skipped'])} skipped",
            "results": results,
            "team_stats": {
                "current_members": current_count,
                "limit": team_members_limit,
                "remaining_slots": max(0, team_members_limit - current_count)
            }
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Error processing CSV file: {str(e)}"
        )


@router.get("/organizations/{organization_id}/members/template")
async def download_import_template(
    organization_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Download CSV template for importing team members
    """
    
    # Create CSV template
    output = StringIO()
    writer = csv.writer(output)
    
    # Write header
    writer.writerow(['Email', 'First Name', 'Last Name', 'Role'])
    
    # Write example rows
    writer.writerow(['john.doe@example.com', 'John', 'Doe', 'member'])
    writer.writerow(['jane.smith@example.com', 'Jane', 'Smith', 'admin'])
    
    output.seek(0)
    
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={
            "Content-Disposition": "attachment; filename=team_members_import_template.csv"
        }
    )

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime, timedelta, timezone
from app.core.database import get_db
from app.core.security import get_current_user, get_password_hash
from app.core.email import email_service
from app.models.user import User
from app.models.organization import Organization
from app.models.team import Team
from app.models.invitation import Invitation, InvitationType, InvitationStatus
from app.models.associations import UserOrganization, UserTeam, OrganizationRole, TeamRole
from app.schemas.invitation import (
    OrganizationInvitationCreate,
    TeamInvitationCreate,
    InvitationResponse,
    InvitationAccept,
    InvitationListResponse
)
from app.services.quota_service import QuotaService, QuotaExceededError

router = APIRouter()

@router.post("/organization", response_model=InvitationResponse)
def invite_to_organization(
    invitation: OrganizationInvitationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Invite a user to join an organization"""
    
    # Check team member quota before inviting
    quota_service = QuotaService(db)
    try:
        quota_service.check_team_member_quota(current_user, invitation.organization_id)
    except QuotaExceededError as e:
        # Log quota exceeded error
        import logging
        logger = logging.getLogger(__name__)
        logger.error(
            f"TEAM MEMBER QUOTA EXCEEDED - User {current_user.email} (Org {invitation.organization_id}): "
            f"Current team members: {e.current}/{e.limit}"
        )
        
        raise HTTPException(
            status_code=403,
            detail={
                "error_code": "TEAM_MEMBER_QUOTA_EXCEEDED",
                "message": e.message,
                "quota_type": e.quota_type,
                "current_usage": e.current,
                "quota_limit": e.limit,
                "remaining": max(0, e.limit - e.current),
                "upgrade_required": True,
                "action_required": "Please upgrade your package to invite more team members."
            }
        )
    
    # Check if current user can invite to this organization
    user_org = db.query(UserOrganization).filter(
        UserOrganization.user_id == current_user.id,
        UserOrganization.organization_id == invitation.organization_id,
        UserOrganization.role.in_([OrganizationRole.ADMIN, OrganizationRole.OWNER]),
        UserOrganization.is_active == True
    ).first()
    
    if not user_org:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions to invite users to this organization"
        )
    
    # Get organization details
    organization = db.query(Organization).filter(Organization.id == invitation.organization_id).first()
    if not organization:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organization not found"
        )
    
    # Check if user is already a member
    existing_user = db.query(User).filter(User.email == invitation.email).first()
    if existing_user:
        existing_membership = db.query(UserOrganization).filter(
            UserOrganization.user_id == existing_user.id,
            UserOrganization.organization_id == invitation.organization_id,
            UserOrganization.is_active == True
        ).first()
        
        if existing_membership:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User is already a member of this organization"
            )
    
    # Check for existing pending invitation
    existing_invitation = db.query(Invitation).filter(
        Invitation.email == invitation.email,
        Invitation.organization_id == invitation.organization_id,
        Invitation.status == InvitationStatus.PENDING
    ).first()
    
    if existing_invitation:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invitation already sent to this email for this organization"
        )
    
    # Create invitation
    db_invitation = Invitation(
        token=Invitation.generate_token(),
        email=invitation.email,
        invitation_type=InvitationType.ORGANIZATION,
        invited_by_user_id=current_user.id,
        organization_id=invitation.organization_id,
        organization_role=invitation.role.value,
        message=invitation.message,
        expires_at=datetime.now(timezone.utc) + timedelta(days=7)  # 7 days expiry
    )
    
    db.add(db_invitation)
    db.commit()
    db.refresh(db_invitation)
    
    # Send invitation email using sender's personal SMTP
    invited_by_name = f"{current_user.first_name} {current_user.last_name}".strip() or current_user.email
    email_service.send_organization_invitation(
        email=invitation.email,
        token=db_invitation.token,
        organization_name=organization.name,
        invited_by_name=invited_by_name,
        role=invitation.role.value,
        message=invitation.message,
        sender_user=current_user  # Use sender's SMTP
    )
    
    return db_invitation

@router.post("/team", response_model=InvitationResponse)
def invite_to_team(
    invitation: TeamInvitationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Invite a user to join a team"""
    
    # Get team and organization details
    team = db.query(Team).filter(Team.id == invitation.team_id).first()
    if not team:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Team not found"
        )
    
    # Check if current user can invite to this team (team lead or org admin)
    user_team = db.query(UserTeam).filter(
        UserTeam.user_id == current_user.id,
        UserTeam.team_id == invitation.team_id,
        UserTeam.role == TeamRole.TEAM_LEAD,
        UserTeam.is_active == True
    ).first()
    
    user_org = db.query(UserOrganization).filter(
        UserOrganization.user_id == current_user.id,
        UserOrganization.organization_id == team.organization_id,
        UserOrganization.role.in_([OrganizationRole.ADMIN, OrganizationRole.OWNER]),
        UserOrganization.is_active == True
    ).first()
    
    if not user_team and not user_org:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions to invite users to this team"
        )
    
    # Check if user exists and is member of organization
    existing_user = db.query(User).filter(User.email == invitation.email).first()
    if existing_user:
        # Must be organization member first
        org_membership = db.query(UserOrganization).filter(
            UserOrganization.user_id == existing_user.id,
            UserOrganization.organization_id == team.organization_id,
            UserOrganization.is_active == True
        ).first()
        
        if not org_membership:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User must be a member of the organization before joining a team"
            )
        
        # Check if already team member
        existing_team_membership = db.query(UserTeam).filter(
            UserTeam.user_id == existing_user.id,
            UserTeam.team_id == invitation.team_id,
            UserTeam.is_active == True
        ).first()
        
        if existing_team_membership:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User is already a member of this team"
            )
    
    # Check for existing pending invitation
    existing_invitation = db.query(Invitation).filter(
        Invitation.email == invitation.email,
        Invitation.team_id == invitation.team_id,
        Invitation.status == InvitationStatus.PENDING
    ).first()
    
    if existing_invitation:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invitation already sent to this email for this team"
        )
    
    # Create invitation
    db_invitation = Invitation(
        token=Invitation.generate_token(),
        email=invitation.email,
        invitation_type=InvitationType.TEAM,
        invited_by_user_id=current_user.id,
        organization_id=team.organization_id,
        team_id=invitation.team_id,
        team_role=invitation.role.value,
        message=invitation.message,
        expires_at=datetime.now(timezone.utc) + timedelta(days=7)  # 7 days expiry
    )
    
    db.add(db_invitation)
    db.commit()
    db.refresh(db_invitation)
    
    # Send invitation email
    invited_by_name = f"{current_user.first_name} {current_user.last_name}".strip() or current_user.email
    email_service.send_team_invitation(
        email=invitation.email,
        token=db_invitation.token,
        team_name=team.name,
        organization_name=team.organization.name,
        invited_by_name=invited_by_name,
        role=invitation.role.value,
        message=invitation.message
    )
    
    return db_invitation

@router.post("/accept", response_model=dict)
def accept_invitation(
    accept_data: InvitationAccept,
    db: Session = Depends(get_db)
):
    """Accept an invitation"""
    
    # Find invitation
    invitation = db.query(Invitation).filter(
        Invitation.token == accept_data.token,
        Invitation.status == InvitationStatus.PENDING
    ).first()
    
    if not invitation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invalid or expired invitation"
        )
    
    # Check if expired
    if datetime.now(timezone.utc) > invitation.expires_at:
        invitation.status = InvitationStatus.EXPIRED
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invitation has expired"
        )
    
    # Find or create user
    user = db.query(User).filter(User.email == invitation.email).first()
    
    if not user:
        # Create new user if password provided
        if not accept_data.password:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Password required for new user registration"
            )
        
        user = User(
            email=invitation.email,
            password_hash=get_password_hash(accept_data.password),
            is_email_verified=True  # Email verified through invitation acceptance
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    
    # Add user to organization/team based on invitation type
    if invitation.invitation_type == InvitationType.ORGANIZATION:
        # Check if already member
        existing_membership = db.query(UserOrganization).filter(
            UserOrganization.user_id == user.id,
            UserOrganization.organization_id == invitation.organization_id
        ).first()
        
        if existing_membership:
            existing_membership.is_active = True
            existing_membership.role = OrganizationRole(invitation.organization_role)
        else:
            membership = UserOrganization(
                user_id=user.id,
                organization_id=invitation.organization_id,
                role=OrganizationRole(invitation.organization_role)
            )
            db.add(membership)
    
    elif invitation.invitation_type == InvitationType.TEAM:
        # Ensure user is organization member first
        org_membership = db.query(UserOrganization).filter(
            UserOrganization.user_id == user.id,
            UserOrganization.organization_id == invitation.organization_id
        ).first()
        
        if not org_membership:
            # Add as organization member first
            org_membership = UserOrganization(
                user_id=user.id,
                organization_id=invitation.organization_id,
                role=OrganizationRole.MEMBER
            )
            db.add(org_membership)
        
        # Add to team
        existing_team_membership = db.query(UserTeam).filter(
            UserTeam.user_id == user.id,
            UserTeam.team_id == invitation.team_id
        ).first()
        
        if existing_team_membership:
            existing_team_membership.is_active = True
            existing_team_membership.role = TeamRole(invitation.team_role)
        else:
            team_membership = UserTeam(
                user_id=user.id,
                team_id=invitation.team_id,
                role=TeamRole(invitation.team_role)
            )
            db.add(team_membership)
    
    # Mark invitation as accepted
    invitation.status = InvitationStatus.ACCEPTED
    invitation.accepted_at = datetime.now(timezone.utc)
    
    db.commit()
    
    return {"message": "Invitation accepted successfully", "user_id": user.id}

@router.get("/", response_model=List[InvitationListResponse])
def list_sent_invitations(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List invitations sent by current user"""
    
    invitations = db.query(Invitation).filter(
        Invitation.invited_by_user_id == current_user.id
    ).offset(skip).limit(limit).all()
    
    result = []
    for invitation in invitations:
        org_name = invitation.organization.name if invitation.organization else None
        team_name = invitation.team.name if invitation.team else None
        invited_by_name = f"{current_user.first_name} {current_user.last_name}".strip() or current_user.email
        
        result.append(InvitationListResponse(
            id=invitation.id,
            email=invitation.email,
            invitation_type=invitation.invitation_type,
            status=invitation.status,
            organization_name=org_name,
            team_name=team_name,
            invited_by_name=invited_by_name,
            created_at=invitation.created_at,
            expires_at=invitation.expires_at
        ))
    
    return result

"""
Super Admin Invitation System
Allows Super Admins to invite other users to become Super Admins
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional
from pydantic import BaseModel, EmailStr
from datetime import datetime, timezone, timedelta
import secrets
import logging

from app.core.database import get_db
from app.core.permissions import require_super_admin
from app.core.security import get_password_hash
from app.core.email import EmailService
from app.models.user import User, UserRole
from app.models.invitation import Invitation, InvitationType, InvitationStatus

router = APIRouter()
logger = logging.getLogger(__name__)


class SuperAdminInviteRequest(BaseModel):
    """Request to invite a Super Admin"""
    email: EmailStr
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    message: Optional[str] = None


class PromoteToSuperAdminRequest(BaseModel):
    """Request to promote existing user to Super Admin"""
    user_id: int


@router.post("/invite-super-admin")
async def invite_super_admin(
    request: SuperAdminInviteRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """
    Invite a new user to become Super Admin
    Only existing Super Admins can send invitations
    """
    
    # Check if user already exists
    existing_user = db.query(User).filter(User.email == request.email).first()
    
    if existing_user:
        if existing_user.role == UserRole.SUPER_ADMIN:
            raise HTTPException(
                status_code=400,
                detail=f"User {request.email} is already a Super Admin"
            )
        else:
            raise HTTPException(
                status_code=400,
                detail=f"User {request.email} already exists. Use promote endpoint instead."
            )
    
    # Check if there's already a pending invitation
    pending_invite = db.query(Invitation).filter(
        Invitation.email == request.email,
        Invitation.invitation_type == InvitationType.SUPER_ADMIN,
        Invitation.status == InvitationStatus.PENDING
    ).first()
    
    if pending_invite:
        raise HTTPException(
            status_code=400,
            detail=f"Pending Super Admin invitation already exists for {request.email}"
        )
    
    # Generate invitation token
    token = secrets.token_urlsafe(32)
    expires_at = datetime.now(timezone.utc) + timedelta(days=7)  # 7 days to accept
    
    try:
        # Prepare extra data
        extra_data_dict = {}
        if request.first_name:
            extra_data_dict["first_name"] = request.first_name
        if request.last_name:
            extra_data_dict["last_name"] = request.last_name
        if request.message:
            extra_data_dict["message"] = request.message
        extra_data_dict["invited_by_email"] = current_user.email
        
        # Create invitation
        invitation = Invitation(
            email=request.email,
            token=token,
            invitation_type=InvitationType.SUPER_ADMIN,
            invited_by_id=current_user.id,
            expires_at=expires_at,
            status=InvitationStatus.PENDING,
            extra_data=extra_data_dict,
            organization_id=None,  # Explicitly set to None for Super Admin invites
            team_id=None,
            organization_role=None,
            team_role=None,
            message=request.message
        )
        
        db.add(invitation)
        db.commit()
        db.refresh(invitation)
    except Exception as e:
        db.rollback()
        import traceback
        error_detail = traceback.format_exc()
        print(f"Error creating invitation: {str(e)}")
        print(f"Full traceback: {error_detail}")
        raise HTTPException(status_code=500, detail=f"Error creating invitation: {str(e)}")
    
    # Send invitation email via SMTP
    from app.core.config import settings
    invitation_link = f"{settings.FRONTEND_URL}/accept-super-admin-invite?token={token}"
    
    email_sent = EmailService.send_super_admin_invitation(
        to_email=request.email,
        invitation_link=invitation_link,
        invited_by_name=f"{current_user.first_name} {current_user.last_name}" if current_user.first_name else current_user.email,
        first_name=request.first_name,
        last_name=request.last_name
    )
    
    if email_sent:
        logger.info(f" Super Admin invitation email sent to {request.email}")
    else:
        logger.warning(f" Super Admin invitation created but email failed to send to {request.email}")
    
    return {
        "success": True,
        "message": f"Super Admin invitation sent to {request.email}",
        "email_sent": email_sent,
        "invitation": {
            "id": invitation.id,
            "email": request.email,
            "token": token,
            "invitation_link": invitation_link,
            "expires_at": expires_at.isoformat(),
            "invited_by": current_user.email
        }
    }


@router.post("/accept-super-admin-invite/{token}")
async def accept_super_admin_invite(
    token: str,
    password: str,
    db: Session = Depends(get_db)
):
    """
    Accept Super Admin invitation and create account
    No authentication required (public endpoint)
    """
    
    # Find invitation
    invitation = db.query(Invitation).filter(
        Invitation.token == token,
        Invitation.invitation_type == InvitationType.SUPER_ADMIN,
        Invitation.status == InvitationStatus.PENDING
    ).first()
    
    if not invitation:
        raise HTTPException(
            status_code=404,
            detail="Invalid or expired invitation"
        )
    
    # Check if expired
    if invitation.expires_at < datetime.now(timezone.utc):
        invitation.status = InvitationStatus.EXPIRED
        db.commit()
        raise HTTPException(
            status_code=400,
            detail="Invitation has expired"
        )
    
    # Check if user already exists
    existing_user = db.query(User).filter(User.email == invitation.email).first()
    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="User already exists"
        )
    
    # Create Super Admin user
    extra_data = invitation.extra_data or {}
    new_user = User(
        email=invitation.email,
        password_hash=get_password_hash(password),
        first_name=extra_data.get("first_name", ""),
        last_name=extra_data.get("last_name", ""),
        role=UserRole.SUPER_ADMIN,
        is_active=True,
        is_email_verified=True
    )
    
    db.add(new_user)
    
    # Update invitation status
    invitation.status = InvitationStatus.ACCEPTED
    invitation.accepted_at = datetime.now(timezone.utc)
    
    db.commit()
    db.refresh(new_user)
    
    return {
        "success": True,
        "message": "Super Admin account created successfully",
        "user": {
            "id": new_user.id,
            "email": new_user.email,
            "role": new_user.role.value
        }
    }


@router.post("/promote-to-super-admin")
async def promote_to_super_admin(
    request: PromoteToSuperAdminRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """
    Promote an existing user to Super Admin
    Only existing Super Admins can promote users
    """
    
    # Find user
    user = db.query(User).filter(User.id == request.user_id).first()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if user.role == UserRole.SUPER_ADMIN:
        raise HTTPException(
            status_code=400,
            detail=f"User {user.email} is already a Super Admin"
        )
    
    # Promote user
    old_role = user.role.value
    user.role = UserRole.SUPER_ADMIN
    
    db.commit()
    db.refresh(user)
    
    return {
        "success": True,
        "message": f"User {user.email} promoted to Super Admin",
        "user": {
            "id": user.id,
            "email": user.email,
            "old_role": old_role,
            "new_role": user.role.value
        },
        "promoted_by": current_user.email
    }


@router.post("/promote-to-admin")
async def promote_to_admin(
    request: PromoteToSuperAdminRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """
    Promote an existing user to Admin
    Only Super Admins can promote users to Admin
    Admins can then add team members to their organizations
    """
    
    # Find user
    user = db.query(User).filter(User.id == request.user_id).first()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if user.role == UserRole.ADMIN:
        raise HTTPException(
            status_code=400,
            detail=f"User {user.email} is already an Admin"
        )
    
    if user.role == UserRole.SUPER_ADMIN:
        raise HTTPException(
            status_code=400,
            detail=f"Cannot demote Super Admin to Admin. Use revoke endpoint instead."
        )
    
    # Promote user
    old_role = user.role.value
    user.role = UserRole.ADMIN
    
    db.commit()
    db.refresh(user)
    
    return {
        "success": True,
        "message": f"User {user.email} promoted to Admin",
        "user": {
            "id": user.id,
            "email": user.email,
            "old_role": old_role,
            "new_role": user.role.value
        },
        "promoted_by": current_user.email
    }


@router.post("/demote-to-member")
async def demote_to_member(
    request: PromoteToSuperAdminRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """
    Demote a user to Member role
    Only Super Admins can demote users
    """
    
    # Find user
    user = db.query(User).filter(User.id == request.user_id).first()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if user.role == UserRole.MEMBER:
        raise HTTPException(
            status_code=400,
            detail=f"User {user.email} is already a Member"
        )
    
    if user.role == UserRole.SUPER_ADMIN:
        raise HTTPException(
            status_code=400,
            detail=f"Cannot demote Super Admin. Use revoke-super-admin endpoint instead."
        )
    
    # Demote user
    old_role = user.role.value
    user.role = UserRole.MEMBER
    
    db.commit()
    db.refresh(user)
    
    return {
        "success": True,
        "message": f"User {user.email} demoted to Member",
        "user": {
            "id": user.id,
            "email": user.email,
            "old_role": old_role,
            "new_role": user.role.value
        },
        "demoted_by": current_user.email
    }


@router.post("/revoke-super-admin")
async def revoke_super_admin(
    request: PromoteToSuperAdminRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """
    Revoke Super Admin access from a user (demote to Admin)
    Only existing Super Admins can revoke access
    """
    
    # Find user
    user = db.query(User).filter(User.id == request.user_id).first()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if user.role != UserRole.SUPER_ADMIN:
        raise HTTPException(
            status_code=400,
            detail=f"User {user.email} is not a Super Admin"
        )
    
    # Prevent revoking own access
    if user.id == current_user.id:
        raise HTTPException(
            status_code=400,
            detail="Cannot revoke your own Super Admin access"
        )
    
    # Count remaining Super Admins
    super_admin_count = db.query(User).filter(User.role == UserRole.SUPER_ADMIN).count()
    
    if super_admin_count <= 1:
        raise HTTPException(
            status_code=400,
            detail="Cannot revoke access. At least one Super Admin must remain."
        )
    
    # Demote user to Admin
    old_role = user.role.value
    user.role = UserRole.ADMIN
    
    db.commit()
    db.refresh(user)
    
    return {
        "success": True,
        "message": f"Super Admin access revoked from {user.email}",
        "user": {
            "id": user.id,
            "email": user.email,
            "old_role": old_role,
            "new_role": user.role.value
        },
        "revoked_by": current_user.email
    }


@router.get("/super-admin-invitations")
async def list_super_admin_invitations(
    status_filter: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """
    List all Super Admin invitations
    Only Super Admins can view invitations
    """
    
    query = db.query(Invitation).filter(
        Invitation.invitation_type == InvitationType.SUPER_ADMIN
    )
    
    if status_filter:
        try:
            status_enum = InvitationStatus(status_filter)
            query = query.filter(Invitation.status == status_enum)
        except ValueError:
            raise HTTPException(status_code=400, detail=f"Invalid status: {status_filter}")
    
    invitations = query.order_by(Invitation.created_at.desc()).all()
    
    results = []
    for inv in invitations:
        invited_by = db.query(User).filter(User.id == inv.invited_by_id).first()
        results.append({
            "id": inv.id,
            "email": inv.email,
            "status": inv.status.value,
            "invited_by": invited_by.email if invited_by else None,
            "created_at": inv.created_at.isoformat() if inv.created_at else None,
            "expires_at": inv.expires_at.isoformat() if inv.expires_at else None,
            "accepted_at": inv.accepted_at.isoformat() if inv.accepted_at else None
        })
    
    return {
        "success": True,
        "invitations": results,
        "count": len(results)
    }


@router.get("/super-admins")
async def list_super_admins(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """
    List all Super Admin users
    Only Super Admins can view this list
    """
    
    super_admins = db.query(User).filter(User.role == UserRole.SUPER_ADMIN).all()
    
    results = []
    for admin in super_admins:
        results.append({
            "id": admin.id,
            "email": admin.email,
            "first_name": admin.first_name,
            "last_name": admin.last_name,
            "is_active": admin.is_active,
            "created_at": admin.created_at.isoformat() if admin.created_at else None,
            "is_current_user": admin.id == current_user.id
        })
    
    return {
        "success": True,
        "super_admins": results,
        "count": len(results)
    }


@router.delete("/cancel-invitation/{invitation_id}")
async def cancel_super_admin_invitation(
    invitation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """
    Cancel a pending Super Admin invitation
    Only Super Admins can cancel invitations
    """
    
    invitation = db.query(Invitation).filter(
        Invitation.id == invitation_id,
        Invitation.invitation_type == InvitationType.SUPER_ADMIN
    ).first()
    
    if not invitation:
        raise HTTPException(status_code=404, detail="Invitation not found")
    
    if invitation.status != InvitationStatus.PENDING:
        raise HTTPException(
            status_code=400,
            detail=f"Cannot cancel invitation with status: {invitation.status.value}"
        )
    
    invitation.status = InvitationStatus.CANCELLED
    db.commit()
    
    return {
        "success": True,
        "message": f"Invitation to {invitation.email} cancelled"
    }

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime, timedelta, timezone
from app.core.database import get_db
from app.core.security import get_current_user, get_password_hash, verify_password
from app.core.email import email_service  # Mock service for system emails
from app.models.user import User
from app.models.verification import VerificationToken, VerificationType
from app.models.associations import UserOrganization, UserTeam
from app.schemas.user import UserUpdate, UserProfile, UserSearch, ChangePassword
from app.schemas.verification import (
    EmailVerificationRequest,
    EmailVerificationConfirm,
    PasswordResetRequest,
    PasswordResetConfirm,
    VerificationTokenResponse
)

router = APIRouter()

@router.get("/me", response_model=UserProfile)
@router.get("/profile", response_model=UserProfile)
def get_user_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get current user's profile with additional information
    
    Available at both /me and /profile endpoints for compatibility
    """
    
    # Count organizations and teams
    org_count = db.query(UserOrganization).filter(
        UserOrganization.user_id == current_user.id,
        UserOrganization.is_active == True
    ).count()
    
    team_count = db.query(UserTeam).filter(
        UserTeam.user_id == current_user.id,
        UserTeam.is_active == True
    ).count()
    
    return UserProfile(
        **current_user.__dict__,
        organization_count=org_count,
        team_count=team_count
    )

@router.put("/profile", response_model=UserProfile)
def update_user_profile(
    user_update: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update current user's profile"""
    
    # Update user fields
    update_data = user_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if field == "email" and value != current_user.email:
            # If email is being changed, mark as unverified
            setattr(current_user, field, value)
            current_user.is_email_verified = False
        else:
            setattr(current_user, field, value)
    
    db.commit()
    db.refresh(current_user)
    
    # Count organizations and teams
    org_count = db.query(UserOrganization).filter(
        UserOrganization.user_id == current_user.id,
        UserOrganization.is_active == True
    ).count()
    
    team_count = db.query(UserTeam).filter(
        UserTeam.user_id == current_user.id,
        UserTeam.is_active == True
    ).count()
    
    return UserProfile(
        **current_user.__dict__,
        organization_count=org_count,
        team_count=team_count
    )

@router.post("/change-password", response_model=dict)
def change_password(
    password_data: ChangePassword,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Change user's password"""
    
    # Verify current password
    if not verify_password(password_data.current_password, current_user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect"
        )
    
    # Update password
    current_user.password_hash = get_password_hash(password_data.new_password)
    db.commit()
    
    return {"message": "Password changed successfully"}

@router.post("/send-verification-email", response_model=VerificationTokenResponse)
def send_verification_email(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Send email verification email to current user"""
    
    if current_user.is_email_verified:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email is already verified"
        )
    
    # Check for existing unused token
    existing_token = db.query(VerificationToken).filter(
        VerificationToken.user_id == current_user.id,
        VerificationToken.token_type == VerificationType.EMAIL_VERIFICATION,
        VerificationToken.is_used == False
    ).first()
    
    if existing_token and not existing_token.is_expired():
        # Use existing token
        token = existing_token
    else:
        # Create new token
        token = VerificationToken(
            token=VerificationToken.generate_token(),
            user_id=current_user.id,
            token_type=VerificationType.EMAIL_VERIFICATION,
            expires_at=datetime.now(timezone.utc) + timedelta(hours=24)
        )
        db.add(token)
        db.commit()
        db.refresh(token)
    
    # Send email
    user_name = f"{current_user.first_name} {current_user.last_name}".strip() or None
    email_service.send_verification_email(
        email=current_user.email,
        token=token.token,
        user_name=user_name
    )
    
    return VerificationTokenResponse(
        message="Verification email sent successfully",
        expires_at=token.expires_at
    )

@router.post("/verify-email", response_model=dict)
def verify_email(
    verify_data: EmailVerificationConfirm,
    db: Session = Depends(get_db)
):
    """Verify user's email address"""
    
    # Find token
    token = db.query(VerificationToken).filter(
        VerificationToken.token == verify_data.token,
        VerificationToken.token_type == VerificationType.EMAIL_VERIFICATION,
        VerificationToken.is_used == False
    ).first()
    
    if not token:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invalid verification token"
        )
    
    if token.is_expired():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Verification token has expired"
        )
    
    # Mark user as verified
    user = token.user
    user.is_email_verified = True
    
    # Mark token as used
    token.is_used = True
    token.used_at = datetime.now(timezone.utc)
    
    db.commit()
    
    return {"message": "Email verified successfully"}

@router.post("/request-password-reset", response_model=VerificationTokenResponse)
def request_password_reset(
    reset_request: PasswordResetRequest,
    db: Session = Depends(get_db)
):
    """Request password reset email"""
    
    # Find user
    user = db.query(User).filter(User.email == reset_request.email).first()
    if not user:
        # Don't reveal if email exists or not
        return VerificationTokenResponse(
            message="If the email exists, a password reset link has been sent"
        )
    
    # Create reset token
    token = VerificationToken(
        token=VerificationToken.generate_token(),
        user_id=user.id,
        token_type=VerificationType.PASSWORD_RESET,
        expires_at=datetime.now(timezone.utc) + timedelta(hours=1)  # 1 hour expiry
    )
    db.add(token)
    db.commit()
    db.refresh(token)
    
    # Send email
    user_name = f"{user.first_name} {user.last_name}".strip() or None
    email_service.send_password_reset_email(
        email=user.email,
        token=token.token,
        user_name=user_name
    )
    
    return VerificationTokenResponse(
        message="If the email exists, a password reset link has been sent",
        expires_at=token.expires_at
    )

@router.post("/reset-password", response_model=dict)
def reset_password(
    reset_data: PasswordResetConfirm,
    db: Session = Depends(get_db)
):
    """Reset user's password using token"""
    
    # Find token
    token = db.query(VerificationToken).filter(
        VerificationToken.token == reset_data.token,
        VerificationToken.token_type == VerificationType.PASSWORD_RESET,
        VerificationToken.is_used == False
    ).first()
    
    if not token:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invalid reset token"
        )
    
    if token.is_expired():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Reset token has expired"
        )
    
    # Update password
    user = token.user
    user.password_hash = get_password_hash(reset_data.new_password)
    
    # Mark token as used
    token.is_used = True
    token.used_at = datetime.now(timezone.utc)
    
    db.commit()
    
    return {"message": "Password reset successfully"}

@router.get("/search", response_model=List[UserSearch])
def search_users(
    q: str,
    limit: int = 10,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Search users by email or name (for invitations)"""
    
    if len(q) < 2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Search query must be at least 2 characters"
        )
    
    # Search by email, first name, or last name
    users = db.query(User).filter(
        User.id != current_user.id,  # Exclude current user
        User.is_active == True,
        (
            User.email.ilike(f"%{q}%") |
            User.first_name.ilike(f"%{q}%") |
            User.last_name.ilike(f"%{q}%")
        )
    ).limit(limit).all()
    
    return users

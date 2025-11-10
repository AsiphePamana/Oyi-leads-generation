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
    """Send verification email to current user"""
    import logging
    logger = logging.getLogger(__name__)
    
    # Check if already verified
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
        logger.info(f"Reusing existing token for user {current_user.id}")
    else:
        # Mark old tokens as used if they exist
        if existing_token:
            existing_token.is_used = True
            existing_token.used_at = datetime.now(timezone.utc)
            logger.info(f"Marked expired token as used for user {current_user.id}")
        
        # Create new token
        token = VerificationToken(
            token=VerificationToken.generate_token(),
            user_id=current_user.id,
            token_type=VerificationType.EMAIL_VERIFICATION,
            expires_at=datetime.now(timezone.utc) + timedelta(hours=24)
        )
        db.add(token)
        db.commit()
        logger.info(f"Created new verification token for user {current_user.id}: {token.token[:8]}...")
    
    # Send email
    user_name = f"{current_user.first_name} {current_user.last_name}".strip() or None
    email_service.send_verification_email(
        email=current_user.email,
        token=token.token,
        user_name=user_name
    )
    
    logger.info(f"Verification email sent to {current_user.email}")
    
    return VerificationTokenResponse(
        message="Verification email sent successfully",
        expires_at=token.expires_at
    )


@router.post("/resend-verification-email", response_model=VerificationTokenResponse)
def resend_verification_email_public(
    request: EmailVerificationRequest,
    db: Session = Depends(get_db)
):
    """Resend verification email to a specific email address (public endpoint)"""
    import logging
    logger = logging.getLogger(__name__)
    
    # Find user
    user = db.query(User).filter(User.email == request.email).first()
    
    if not user:
        # Don't reveal if user exists or not for security
        return VerificationTokenResponse(
            message="If the email exists and is not verified, a verification link has been sent"
        )
    
    # Check if already verified
    if user.is_email_verified:
        return VerificationTokenResponse(
            message="Email is already verified"
        )
    
    # Check for recent token to prevent spam
    recent_token = db.query(VerificationToken).filter(
        VerificationToken.user_id == user.id,
        VerificationToken.token_type == VerificationType.EMAIL_VERIFICATION,
        VerificationToken.created_at > datetime.now(timezone.utc) - timedelta(minutes=5)
    ).first()
    
    if recent_token:
        logger.warning(f"Rate limit: Recent token exists for user {user.id}")
        return VerificationTokenResponse(
            message="A verification email was recently sent. Please check your inbox or wait a few minutes before requesting another."
        )
    
    # Mark all old unused tokens as used
    old_tokens = db.query(VerificationToken).filter(
        VerificationToken.user_id == user.id,
        VerificationToken.token_type == VerificationType.EMAIL_VERIFICATION,
        VerificationToken.is_used == False
    ).all()
    
    for old_token in old_tokens:
        old_token.is_used = True
        old_token.used_at = datetime.now(timezone.utc)
    
    # Create new token
    token = VerificationToken(
        token=VerificationToken.generate_token(),
        user_id=user.id,
        token_type=VerificationType.EMAIL_VERIFICATION,
        expires_at=datetime.now(timezone.utc) + timedelta(hours=24)
    )
    db.add(token)
    db.commit()
    
    logger.info(f"Created new verification token for user {user.id} via resend: {token.token[:8]}...")
    
    # Send email
    user_name = f"{user.first_name} {user.last_name}".strip() or None
    email_service.send_verification_email(
        email=user.email,
        token=token.token,
        user_name=user_name
    )
    
    logger.info(f"Verification email resent to {user.email}")
    
    return VerificationTokenResponse(
        message="Verification email sent successfully",
        expires_at=token.expires_at
    )

@router.get("/check-verification-token/{token}", response_model=dict)
def check_verification_token(
    token: str,
    db: Session = Depends(get_db)
):
    """Check if a verification token exists and is valid (for debugging)"""
    import logging
    from urllib.parse import unquote
    logger = logging.getLogger(__name__)
    
    # Normalize token
    normalized_token = unquote(token).strip()
    logger.info(f"Checking token: {normalized_token[:8]}...")
    
    # Find token
    db_token = db.query(VerificationToken).filter(
        VerificationToken.token == normalized_token,
        VerificationToken.token_type == VerificationType.EMAIL_VERIFICATION
    ).first()
    
    if not db_token:
        return {
            "exists": False,
            "message": "Token not found in database"
        }
    
    return {
        "exists": True,
        "is_used": db_token.is_used,
        "is_expired": db_token.is_expired(),
        "expires_at": db_token.expires_at.isoformat(),
        "created_at": db_token.created_at.isoformat(),
        "used_at": db_token.used_at.isoformat() if db_token.used_at else None,
        "message": "Token found"
    }


@router.post("/verify-email", response_model=dict)
def verify_email(
    verify_data: EmailVerificationConfirm,
    db: Session = Depends(get_db)
):
    """Verify user's email address"""
    import logging
    logger = logging.getLogger(__name__)
    
    # Enhanced logging - Log full token for debugging
    logger.info("=" * 70)
    logger.info("🔍 EMAIL VERIFICATION ATTEMPT")
    logger.info("=" * 70)
    logger.info(f"📧 Token received: {verify_data.token}")
    logger.info(f"📧 Token length: {len(verify_data.token)}")
    logger.info(f"📧 Token preview: {verify_data.token[:8]}...{verify_data.token[-8:]}")
    
    # Check total tokens in database
    total_tokens = db.query(VerificationToken).filter(
        VerificationToken.token_type == VerificationType.EMAIL_VERIFICATION
    ).count()
    logger.info(f"📊 Total EMAIL_VERIFICATION tokens in database: {total_tokens}")
    
    # Check unused tokens
    unused_tokens = db.query(VerificationToken).filter(
        VerificationToken.token_type == VerificationType.EMAIL_VERIFICATION,
        VerificationToken.is_used == False
    ).count()
    logger.info(f"📊 Unused EMAIL_VERIFICATION tokens: {unused_tokens}")
    
    # Find token
    logger.info("🔎 Searching for token in database...")
    token = db.query(VerificationToken).filter(
        VerificationToken.token == verify_data.token,
        VerificationToken.token_type == VerificationType.EMAIL_VERIFICATION,
        VerificationToken.is_used == False
    ).first()
    
    if not token:
        logger.error("❌ Token NOT found with is_used=False filter")
        
        # Check if token exists but is already used
        used_token = db.query(VerificationToken).filter(
            VerificationToken.token == verify_data.token,
            VerificationToken.token_type == VerificationType.EMAIL_VERIFICATION
        ).first()
        
        if used_token:
            logger.warning(f"⚠️  Token exists but already used!")
            logger.warning(f"   Token ID: {used_token.id}")
            logger.warning(f"   User ID: {used_token.user_id}")
            logger.warning(f"   Used at: {used_token.used_at}")
            logger.warning(f"   Created at: {used_token.created_at}")
            logger.warning(f"   Expires at: {used_token.expires_at}")
            
            # IDEMPOTENT FIX: Check if user is already verified
            user = used_token.user
            if user.is_email_verified:
                # User already verified - return success (idempotent behavior)
                logger.info(f"✅ User {user.id} ({user.email}) already verified - returning success")
                logger.info(f"   This is expected behavior for duplicate verification attempts")
                return {
                    "message": "Email already verified",
                    "status": "already_verified",
                    "email": user.email
                }
            else:
                # Token used but user not verified (edge case - shouldn't happen)
                logger.error(f"❌ INCONSISTENT STATE: Token used but user {user.id} not verified!")
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Verification link already used but email not verified. Please request a new verification email."
                )
        else:
            logger.error("❌ Token does NOT exist in database at all!")
            
            # List recent tokens for debugging
            recent_tokens = db.query(VerificationToken).filter(
                VerificationToken.token_type == VerificationType.EMAIL_VERIFICATION
            ).order_by(VerificationToken.created_at.desc()).limit(5).all()
            
            logger.error(f"📋 Last 5 verification tokens in database:")
            for idx, t in enumerate(recent_tokens, 1):
                logger.error(f"   {idx}. Token: {t.token[:8]}...{t.token[-8:]}")
                logger.error(f"      User ID: {t.user_id}, Used: {t.is_used}, Created: {t.created_at}")
            
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Invalid verification token. The link may be incorrect or expired."
            )
    
    logger.info("✅ Token found in database!")
    logger.info(f"   Token ID: {token.id}")
    logger.info(f"   User ID: {token.user_id}")
    logger.info(f"   Created at: {token.created_at}")
    logger.info(f"   Expires at: {token.expires_at}")
    logger.info(f"   Is used: {token.is_used}")
    
    if token.is_expired():
        logger.warning(f"⚠️  Token expired at {token.expires_at}")
        logger.warning(f"   Current time: {datetime.now(timezone.utc)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Verification token has expired. Please request a new verification email."
        )
    
    # Mark user as verified
    user = token.user
    logger.info(f"👤 User found: {user.email} (ID: {user.id})")
    logger.info(f"   Current verification status: {user.is_email_verified}")
    
    logger.info("🔄 Setting is_email_verified=True...")
    user.is_email_verified = True
    
    # Mark token as used
    logger.info("🔄 Marking token as used...")
    token.is_used = True
    token.used_at = datetime.now(timezone.utc)
    
    logger.info("💾 Committing to database...")
    db.commit()
    
    # Refresh and verify
    db.refresh(user)
    logger.info(f"✅ After commit - User verification status: {user.is_email_verified}")
    
    logger.info(f"🎉 Email verification successful for user {user.id} ({user.email})")
    logger.info("=" * 70)
    
    return {"message": "Email verified successfully"}


@router.post("/resend-verification-email", response_model=dict)
def resend_verification_email(
    email: str,
    db: Session = Depends(get_db)
):
    """
    Resend verification email to user
    Creates new token and invalidates old ones
    """
    import logging
    logger = logging.getLogger(__name__)
    
    logger.info("=" * 70)
    logger.info("🔄 RESEND VERIFICATION EMAIL REQUEST")
    logger.info("=" * 70)
    logger.info(f"📧 Email: {email}")
    
    # Find user
    user = db.query(User).filter(User.email == email).first()
    
    if not user:
        # Security: Don't reveal if email exists or not
        logger.info(f"⚠️  Email not found in database: {email}")
        logger.info(f"   Returning generic success message for security")
        return {
            "message": "If this email is registered, a verification link has been sent.",
            "status": "sent"
        }
    
    logger.info(f"✅ User found: ID {user.id}, Name: {user.first_name} {user.last_name}")
    
    # Check if already verified
    if user.is_email_verified:
        logger.info(f"✅ User {user.id} already verified")
        return {
            "message": "Email already verified",
            "status": "already_verified"
        }
    
    logger.info(f"🔍 User {user.id} not verified yet, generating new token...")
    
    # Invalidate old unused tokens for this user (security best practice)
    old_tokens_count = db.query(VerificationToken).filter(
        VerificationToken.user_id == user.id,
        VerificationToken.token_type == VerificationType.EMAIL_VERIFICATION,
        VerificationToken.is_used == False
    ).update({
        "is_used": True,
        "used_at": datetime.now(timezone.utc)
    })
    
    if old_tokens_count > 0:
        logger.info(f"🗑️  Invalidated {old_tokens_count} old unused token(s)")
    
    # Create new token
    new_token_string = VerificationToken.generate_token()
    new_token = VerificationToken(
        token=new_token_string,
        user_id=user.id,
        token_type=VerificationType.EMAIL_VERIFICATION,
        expires_at=datetime.now(timezone.utc) + timedelta(hours=24)
    )
    db.add(new_token)
    db.commit()
    db.refresh(new_token)
    
    logger.info(f"✅ Created new token:")
    logger.info(f"   Token ID: {new_token.id}")
    logger.info(f"   Token: {new_token.token[:8]}...{new_token.token[-8:]}")
    logger.info(f"   Expires at: {new_token.expires_at}")
    
    # Send verification email
    user_name = f"{user.first_name} {user.last_name}".strip() or None
    
    try:
        email_sent = email_service.send_verification_email(
            email=user.email,
            token=new_token.token,
            user_name=user_name
        )
        
        if email_sent:
            logger.info(f"✅ Verification email sent successfully to {user.email}")
            logger.info("=" * 70)
            return {
                "message": "Verification email sent. Please check your inbox.",
                "status": "sent"
            }
        else:
            logger.error(f"❌ Failed to send verification email to {user.email}")
            logger.info("=" * 70)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to send verification email. Please try again later."
            )
    except Exception as e:
        logger.error(f"❌ Exception while sending email: {e}")
        logger.info("=" * 70)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send verification email. Please try again later."
        )


@router.post("/request-password-reset", response_model=VerificationTokenResponse)
def request_password_reset(
    reset_request: PasswordResetRequest,
    db: Session = Depends(get_db)
):
    """Request password reset email"""
    import logging
    logger = logging.getLogger(__name__)
    
    logger.info("=" * 70)
    logger.info("🔑 PASSWORD RESET REQUEST")
    logger.info("=" * 70)
    logger.info(f"📧 Email: {reset_request.email}")
    
    # Find user
    user = db.query(User).filter(User.email == reset_request.email).first()
    if not user:
        # Don't reveal if email exists or not (security)
        logger.info(f"⚠️  Email not found in database: {reset_request.email}")
        logger.info(f"   Returning generic message for security")
        logger.info("=" * 70)
        return VerificationTokenResponse(
            message="If the email exists, a password reset link has been sent"
        )
    
    logger.info(f"✅ User found: ID {user.id}, Name: {user.first_name} {user.last_name}")
    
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
    
    logger.info(f"✅ Created password reset token:")
    logger.info(f"   Token ID: {token.id}")
    logger.info(f"   Token: {token.token[:8]}...{token.token[-8:]}")
    logger.info(f"   Expires at: {token.expires_at}")
    
    # Send email with error handling
    user_name = f"{user.first_name} {user.last_name}".strip() or None
    
    try:
        email_sent = email_service.send_password_reset_email(
            email=user.email,
            token=token.token,
            user_name=user_name
        )
        
        if email_sent:
            logger.info(f"✅ Password reset email sent successfully to {user.email}")
            logger.info("=" * 70)
        else:
            logger.error(f"❌ Failed to send password reset email to {user.email}")
            logger.error(f"   SMTP or email service error occurred")
            logger.info("=" * 70)
    except Exception as e:
        logger.error(f"❌ Exception while sending password reset email: {e}")
        logger.info("=" * 70)
    
    # Always return generic message for security (don't reveal if email exists)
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

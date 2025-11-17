from fastapi import APIRouter, Depends, HTTPException, status, Response
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from datetime import datetime, timedelta, timezone
import logging
import traceback
from app.core.database import get_db
from app.core.security import (
    get_password_hash, 
    verify_password, 
    create_access_token,
    get_current_user,
    security
)
from app.core.email import email_service
from app.models.user import User, UserRole
from app.models.organization import Organization
from app.models.associations import UserOrganization, OrganizationRole
from app.models.verification import VerificationToken, VerificationType
from app.schemas.user import UserCreate, UserLogin, UserResponse, Token

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("/register")
def register_user(user: UserCreate, db: Session = Depends(get_db)):
    """Register a new user and send verification email."""
    try:
        # Check if user already exists
        db_user = db.query(User).filter(User.email == user.email).first()
        if db_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        # Create new user
        hashed_password = get_password_hash(user.password)
        db_user = User(
            email=user.email,
            password_hash=hashed_password,
            first_name=user.first_name,
            last_name=user.last_name,
            company_name=user.company_name,
            role=user.role
        )
        
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        
        # Auto-create organization for new user
        if user.company_name:
            org_name = user.company_name
        else:
            org_name = f"{user.first_name}'s Organization"
        
        new_org = Organization(
            name=org_name,
            created_by_user_id=db_user.id  # Set the creator
        )
        db.add(new_org)
        db.commit()
        db.refresh(new_org)
        
        # Link user to organization as owner
        user_org = UserOrganization(
            user_id=db_user.id,
            organization_id=new_org.id,
            role=OrganizationRole.OWNER
        )
        db.add(user_org)
        db.commit()
        
        # Create verification token
        logger.info("=" * 70)
        logger.info("🎫 CREATING VERIFICATION TOKEN")
        logger.info("=" * 70)
        
        generated_token = VerificationToken.generate_token()
        logger.info(f"📝 Generated token: {generated_token}")
        logger.info(f"📝 Token length: {len(generated_token)}")
        
        verification_token = VerificationToken(
            token=generated_token,
            user_id=db_user.id,
            token_type=VerificationType.EMAIL_VERIFICATION,
            expires_at=datetime.now(timezone.utc) + timedelta(hours=24)
        )
        db.add(verification_token)
        db.commit()
        db.refresh(verification_token)
        
        logger.info(f"✅ Token saved to database:")
        logger.info(f"   Token ID: {verification_token.id}")
        logger.info(f"   User ID: {verification_token.user_id}")
        logger.info(f"   User Email: {db_user.email}")
        logger.info(f"   Token: {verification_token.token}")
        logger.info(f"   Token Type: {verification_token.token_type}")
        logger.info(f"   Expires at: {verification_token.expires_at}")
        logger.info(f"   Is used: {verification_token.is_used}")
        
        # Send verification email
        user_name = f"{db_user.first_name} {db_user.last_name}".strip() or None
        
        from app.core.config import settings
        verification_url = f"{settings.FRONTEND_URL}/verify-email?token={verification_token.token}"
        logger.info(f"📧 Verification URL that will be sent:")
        logger.info(f"   {verification_url}")
        logger.info(f"   FRONTEND_URL: {settings.FRONTEND_URL}")
        
        email_sent = email_service.send_verification_email(
            email=db_user.email,
            token=verification_token.token,
            user_name=user_name
        )
        
        if email_sent:
            logger.info(f"✅ Verification email sent successfully to {db_user.email}")
        else:
            logger.error(f"❌ Failed to send verification email to {db_user.email}")
        
        logger.info("=" * 70)
        
        # Return success response without full user object (avoid Pydantic issues)
        return {
            "id": db_user.id,
            "email": db_user.email,
            "first_name": db_user.first_name,
            "last_name": db_user.last_name,
            "company_name": db_user.company_name,
            "role": db_user.role.value if hasattr(db_user.role, 'value') else str(db_user.role),
            "is_active": db_user.is_active,
            "is_email_verified": db_user.is_email_verified,
            "created_at": db_user.created_at.isoformat() if db_user.created_at else None,
            "updated_at": db_user.updated_at.isoformat() if db_user.updated_at else None,
            "message": "Registration successful! Please check your email to verify your account."
        }
    except HTTPException:
        # Re-raise HTTP exceptions (like "Email already registered")
        raise
    except Exception as e:
        # Log the full error for debugging
        logger.error(f"Registration error: {str(e)}")
        logger.error(traceback.format_exc())
        # Rollback the transaction
        db.rollback()
        # Return a generic error message
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Registration failed: {str(e)}"
        )

@router.post("/login", response_model=Token)
def login_user(user_credentials: UserLogin, db: Session = Depends(get_db)):
    """Login user and return access token."""
    # Find user by email
    user = db.query(User).filter(User.email == user_credentials.email).first()
    
    if not user or not verify_password(user_credentials.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )
    
    # Check if email is verified
    if not user.is_email_verified:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Please verify your email before logging in. Check your inbox for the verification link."
        )
    
    # Create access token
    access_token = create_access_token(data={"sub": user.email})
    
    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


def get_current_user_with_response(
    response: Response,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    """Get current user with response object for token refresh."""
    from app.core.security import verify_token, create_access_token
    from app.core.config import settings
    
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    email = verify_token(credentials.credentials)
    if email is None:
        raise credentials_exception
    
    user = db.query(User).filter(User.email == email).first()
    if user is None:
        raise credentials_exception
    
    # Sliding session: Issue new token with fresh 24-hour expiration
    new_token = create_access_token(
        data={"sub": user.email},
        expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    
    # Add new token to response header
    response.headers["X-New-Token"] = new_token
    response.headers["Access-Control-Expose-Headers"] = "X-New-Token"
    
    return user

@router.get("/me")
def get_current_user_me(
    current_user: User = Depends(get_current_user_with_response), 
    db: Session = Depends(get_db)
):
    """Get current authenticated user information with package status
    
    This endpoint is called by the frontend after login to verify authentication
    and get user profile data including package information.
    """
    # Get user's organization and package info
    user_org = db.query(UserOrganization).filter(
        UserOrganization.user_id == current_user.id,
        UserOrganization.is_active == True
    ).first()
    
    package_info = None
    has_approved_package = False
    pending_package_request = None
    
    if user_org:
        organization = db.query(Organization).filter(
            Organization.id == user_org.organization_id
        ).first()
        
        if organization and organization.package_id:
            from app.models.package import Package
            package = db.query(Package).filter(Package.id == organization.package_id).first()
            if package:
                has_approved_package = True
                package_info = {
                    "id": package.id,
                    "name": package.name,
                    "display_name": package.display_name,
                    "is_trial": package.is_trial
                }
    
    # Check for pending package requests
    from app.models.package_request import PackageRequest, RequestStatus
    pending_request = db.query(PackageRequest).filter(
        PackageRequest.user_id == current_user.id,
        PackageRequest.status == RequestStatus.PENDING
    ).first()
    
    if pending_request:
        from app.models.package import Package
        requested_package = db.query(Package).filter(Package.id == pending_request.package_id).first()
        pending_package_request = {
            "id": pending_request.id,
            "package_name": requested_package.display_name if requested_package else "Unknown",
            "requested_at": pending_request.requested_at.isoformat()
        }
    
    return {
        "id": current_user.id,
        "email": current_user.email,
        "first_name": current_user.first_name,
        "last_name": current_user.last_name,
        "company_name": current_user.company_name,
        "role": current_user.role.value if hasattr(current_user.role, 'value') else str(current_user.role),
        "is_active": current_user.is_active,
        "is_email_verified": current_user.is_email_verified,
        "created_at": current_user.created_at.isoformat() if current_user.created_at else None,
        "updated_at": current_user.updated_at.isoformat() if current_user.updated_at else None,
        "is_superuser": current_user.role == UserRole.SUPER_ADMIN,
        "has_approved_package": has_approved_package,
        "package": package_info,
        "pending_package_request": pending_package_request,
        "requires_package_selection": not has_approved_package and not pending_package_request
    }

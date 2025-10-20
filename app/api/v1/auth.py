from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import (
    get_password_hash, 
    verify_password, 
    create_access_token,
    get_current_user
)
from app.models.user import User
from app.models.organization import Organization
from app.models.associations import UserOrganization, OrganizationRole
from app.schemas.user import UserCreate, UserLogin, UserResponse, Token

router = APIRouter()

@router.post("/register", response_model=UserResponse)
def register_user(user: UserCreate, db: Session = Depends(get_db)):
    """Register a new user."""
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
    
    new_org = Organization(name=org_name)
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
    
    return db_user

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
    
    # Create access token
    access_token = create_access_token(data={"sub": user.email})
    
    return {
        "access_token": access_token,
        "token_type": "bearer"
    }

@router.get("/me")
def get_current_user_info(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Get current user information with package status."""
    
    # Get user's organization and package info
    user_org = db.query(UserOrganization).filter(
        UserOrganization.user_id == current_user.id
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
                    "is_trial": package.is_trial,
                    "features": {
                        "google_maps_scraping": package.allow_google_maps,
                        "linkedin_scraping": package.allow_linkedin,
                        "facebook_scraping": package.allow_facebook,
                        "ai_email_generation": package.ai_email_generation,
                        "ai_response_analysis": package.ai_response_analysis,
                        "ai_lead_scoring": package.ai_lead_scoring
                    },
                    "quotas": {
                        "lead_generation_limit": package.lead_generation_limit,
                        "email_sending_limit": package.email_sending_limit,
                        "team_members_limit": package.team_members_limit,
                        "campaigns_limit": package.campaigns_limit
                    }
                }
    
    # Check for pending package requests (check for ALL users, not just those with orgs)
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
        "role": current_user.role,
        "is_active": current_user.is_active,
        "is_superuser": current_user.role == "super_admin",  # Check if role is super_admin
        "has_approved_package": has_approved_package,
        "package": package_info,
        "pending_package_request": pending_package_request,
        "requires_package_selection": not has_approved_package and not pending_package_request
    }

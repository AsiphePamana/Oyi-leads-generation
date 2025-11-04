"""
Package Management API (Super Admin Only)
Manage subscription packages and assign to organizations
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel, validator, Field
from datetime import datetime, timezone, timedelta

from app.core.database import get_db
from app.core.permissions import require_super_admin
from app.models.user import User
from app.models.package import Package
from app.models.price_history import PriceHistory
from app.models.organization import Organization

router = APIRouter()


class PackageCreate(BaseModel):
    """Create package request with validation"""
    name: str = Field(..., min_length=2, max_length=50, description="Unique package identifier")
    display_name: str = Field(..., min_length=2, max_length=100, description="Display name for package")
    description: Optional[str] = Field(None, max_length=500, description="Package description")
    price_monthly: float = Field(..., ge=0, description="Monthly price (must be >= 0)")
    price_yearly: float = Field(..., ge=0, description="Yearly price (must be >= 0)")
    
    @validator('price_monthly')
    def validate_monthly_price(cls, v):
        if v < 0:
            raise ValueError('Monthly price cannot be negative')
        if v > 100000:
            raise ValueError('Monthly price cannot exceed $100,000')
        return round(v, 2)
    
    @validator('price_yearly')
    def validate_yearly_price(cls, v, values):
        if v < 0:
            raise ValueError('Yearly price cannot be negative')
        if v > 1000000:
            raise ValueError('Yearly price cannot exceed $1,000,000')
        # Yearly should typically be less than 12x monthly (discount)
        if 'price_monthly' in values and values['price_monthly'] > 0:
            if v > (values['price_monthly'] * 12):
                raise ValueError('Yearly price should not exceed 12x monthly price (no discount)')
        return round(v, 2)
    
    @validator('name')
    def validate_name(cls, v):
        # Only allow lowercase, numbers, and underscores
        if not v.replace('_', '').replace('-', '').isalnum():
            raise ValueError('Package name must contain only letters, numbers, underscores, and hyphens')
        return v.lower()
    
    # Trial settings
    is_trial: bool = False
    trial_duration_days: int = 14
    
    # Scraping platforms
    allow_google_maps: bool = False
    allow_linkedin: bool = False
    allow_facebook: bool = False
    
    # Quotas
    lead_generation_limit: int = Field(1000, ge=0, le=1000000, description="Lead generation limit")
    email_sending_limit: int = Field(1000, ge=0, le=1000000, description="Email sending limit")
    team_members_limit: int = Field(1, ge=1, le=1000, description="Team members limit")
    campaigns_limit: int = Field(5, ge=1, le=1000, description="Campaigns limit")
    
    @validator('trial_duration_days')
    def validate_trial_duration(cls, v, values):
        if values.get('is_trial') and v <= 0:
            raise ValueError('Trial duration must be positive for trial packages')
        if v > 365:
            raise ValueError('Trial duration cannot exceed 365 days')
        return v
    
    # AI features
    ai_email_generation: bool = True
    ai_response_analysis: bool = True
    ai_lead_scoring: bool = True
    
    # Advanced features
    allow_api_access: bool = False
    allow_webhooks: bool = False
    allow_custom_integrations: bool = False
    priority_support: bool = False
    dedicated_account_manager: bool = False
    white_label_options: bool = False
    
    is_default: bool = False


class PackageUpdate(BaseModel):
    """Update package request with validation"""
    display_name: Optional[str] = Field(None, min_length=2, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    price_monthly: Optional[float] = Field(None, ge=0, le=100000)
    price_yearly: Optional[float] = Field(None, ge=0, le=1000000)
    
    @validator('price_monthly')
    def validate_monthly_price(cls, v):
        if v is not None:
            if v < 0:
                raise ValueError('Monthly price cannot be negative')
            return round(v, 2)
        return v
    
    @validator('price_yearly')
    def validate_yearly_price(cls, v):
        if v is not None:
            if v < 0:
                raise ValueError('Yearly price cannot be negative')
            return round(v, 2)
        return v
    
    is_trial: Optional[bool] = None
    trial_duration_days: Optional[int] = None
    
    allow_google_maps: Optional[bool] = None
    allow_linkedin: Optional[bool] = None
    allow_facebook: Optional[bool] = None
    
    lead_generation_limit: Optional[int] = None
    email_sending_limit: Optional[int] = None
    team_members_limit: Optional[int] = None
    campaigns_limit: Optional[int] = None
    
    ai_email_generation: Optional[bool] = None
    ai_response_analysis: Optional[bool] = None
    ai_lead_scoring: Optional[bool] = None
    
    allow_api_access: Optional[bool] = None
    allow_webhooks: Optional[bool] = None
    allow_custom_integrations: Optional[bool] = None
    priority_support: Optional[bool] = None
    dedicated_account_manager: Optional[bool] = None
    white_label_options: Optional[bool] = None
    
    is_active: Optional[bool] = None
    is_default: Optional[bool] = None


class AssignPackageRequest(BaseModel):
    """Assign package to organization"""
    organization_id: int
    package_id: int


@router.get("/packages")
async def list_packages(
    include_inactive: bool = False,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """List all packages (Super Admin only)"""
    query = db.query(Package)
    
    if not include_inactive:
        query = query.filter(Package.is_active == True)
    
    packages = query.order_by(Package.price_monthly).all()
    
    return {
        "packages": [pkg.to_dict() for pkg in packages],
        "count": len(packages)
    }


@router.post("/packages", status_code=status.HTTP_201_CREATED)
async def create_package(
    package_data: PackageCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """Create a new package (Super Admin only)"""
    
    # Check if package name already exists
    existing = db.query(Package).filter(Package.name == package_data.name).first()
    if existing:
        raise HTTPException(
            status_code=400,
            detail=f"Package with name '{package_data.name}' already exists"
        )
    
    # If this is set as default, unset other defaults
    if package_data.is_default:
        db.query(Package).update({"is_default": False})
    
    # Create package
    package = Package(
        name=package_data.name,
        display_name=package_data.display_name,
        description=package_data.description,
        price_monthly=package_data.price_monthly,
        price_yearly=package_data.price_yearly,
        is_trial=package_data.is_trial,
        trial_duration_days=package_data.trial_duration_days,
        allow_google_maps=package_data.allow_google_maps,
        allow_linkedin=package_data.allow_linkedin,
        allow_facebook=package_data.allow_facebook,
        lead_generation_limit=package_data.lead_generation_limit,
        email_sending_limit=package_data.email_sending_limit,
        team_members_limit=package_data.team_members_limit,
        campaigns_limit=package_data.campaigns_limit,
        ai_email_generation=package_data.ai_email_generation,
        ai_response_analysis=package_data.ai_response_analysis,
        ai_lead_scoring=package_data.ai_lead_scoring,
        allow_api_access=package_data.allow_api_access,
        allow_webhooks=package_data.allow_webhooks,
        allow_custom_integrations=package_data.allow_custom_integrations,
        priority_support=package_data.priority_support,
        dedicated_account_manager=package_data.dedicated_account_manager,
        white_label_options=package_data.white_label_options,
        is_default=package_data.is_default
    )
    
    db.add(package)
    db.commit()
    db.refresh(package)
    
    return {
        "success": True,
        "message": "Package created successfully",
        "package": package.to_dict()
    }


@router.get("/packages/{package_id}")
async def get_package(
    package_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """Get package details (Super Admin only)"""
    package = db.query(Package).filter(Package.id == package_id).first()
    
    if not package:
        raise HTTPException(status_code=404, detail="Package not found")
    
    # Get organizations using this package
    orgs = db.query(Organization).filter(Organization.package_id == package_id).all()
    
    return {
        "package": package.to_dict(),
        "organizations_count": len(orgs),
        "organizations": [{"id": org.id, "name": org.name} for org in orgs]
    }


@router.put("/packages/{package_id}")
async def update_package(
    package_id: int,
    package_data: PackageUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """Update package with price history tracking (Super Admin only)"""
    package = db.query(Package).filter(Package.id == package_id).first()
    
    if not package:
        raise HTTPException(status_code=404, detail="Package not found")
    
    # Track price changes
    price_changed = False
    old_price_monthly = package.price_monthly
    old_price_yearly = package.price_yearly
    
    update_data = package_data.dict(exclude_unset=True)
    
    # Check if prices are changing
    if 'price_monthly' in update_data or 'price_yearly' in update_data:
        new_monthly = update_data.get('price_monthly', package.price_monthly)
        new_yearly = update_data.get('price_yearly', package.price_yearly)
        
        if new_monthly != old_price_monthly or new_yearly != old_price_yearly:
            price_changed = True
            
            # Create price history record
            price_history = PriceHistory(
                package_id=package_id,
                old_price_monthly=old_price_monthly,
                old_price_yearly=old_price_yearly,
                new_price_monthly=new_monthly,
                new_yearly=new_yearly,
                changed_by=current_user.id,
                change_type='updated',
                change_reason=f"Price updated by {current_user.email}",
                other_changes={k: v for k, v in update_data.items() if k not in ['price_monthly', 'price_yearly']}
            )
            db.add(price_history)
    
    # If setting as default, unset other defaults
    if package_data.is_default:
        db.query(Package).filter(Package.id != package_id).update({"is_default": False})
    
    # Update fields
    for field, value in update_data.items():
        setattr(package, field, value)
    
    db.commit()
    db.refresh(package)
    
    return {
        "success": True,
        "message": "Package updated successfully" + (" (price change recorded)" if price_changed else ""),
        "package": package.to_dict(),
        "price_changed": price_changed
    }


@router.delete("/packages/{package_id}")
async def delete_package(
    package_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """Delete package (Super Admin only)"""
    package = db.query(Package).filter(Package.id == package_id).first()
    
    if not package:
        raise HTTPException(status_code=404, detail="Package not found")
    
    # Check if any organizations are using this package
    orgs_count = db.query(Organization).filter(Organization.package_id == package_id).count()
    
    if orgs_count > 0:
        raise HTTPException(
            status_code=400,
            detail=f"Cannot delete package. {orgs_count} organizations are using it. Reassign them first."
        )
    
    db.delete(package)
    db.commit()
    
    return {
        "success": True,
        "message": "Package deleted successfully"
    }


@router.post("/packages/assign")
async def assign_package_to_organization(
    request: AssignPackageRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """Assign package to organization (Super Admin only)"""
    
    # Verify package exists
    package = db.query(Package).filter(Package.id == request.package_id).first()
    if not package:
        raise HTTPException(status_code=404, detail="Package not found")
    
    if not package.is_active:
        raise HTTPException(status_code=400, detail="Cannot assign inactive package")
    
    # Verify organization exists
    organization = db.query(Organization).filter(Organization.id == request.organization_id).first()
    if not organization:
        raise HTTPException(status_code=404, detail="Organization not found")
    
    # Assign package
    old_package_id = organization.package_id
    organization.package_id = request.package_id
    
    # Update organization quotas from package
    organization.lead_generation_limit = package.lead_generation_limit
    organization.email_sending_limit = package.email_sending_limit
    
    # If it's a trial package, set trial dates
    if package.is_trial:
        now = datetime.now(timezone.utc)
        organization.trial_start_date = now
        organization.trial_end_date = now + timedelta(days=package.trial_duration_days)
        organization.is_trial_expired = False
    else:
        # Clear trial dates for non-trial packages
        organization.trial_start_date = None
        organization.trial_end_date = None
        organization.is_trial_expired = False
    
    db.commit()
    db.refresh(organization)
    
    return {
        "success": True,
        "message": f"Package '{package.display_name}' assigned to '{organization.name}'",
        "organization": {
            "id": organization.id,
            "name": organization.name,
            "old_package_id": old_package_id,
            "new_package_id": package.id,
            "package_name": package.display_name
        }
    }


@router.post("/packages/seed-defaults")
async def seed_default_packages(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """Seed default packages (Super Admin only)"""
    
    default_packages = [
        {
            "name": "free_trial",
            "display_name": "Free Trial",
            "description": "14-day free trial with Google Maps scraping",
            "price_monthly": 0.0,
            "price_yearly": 0.0,
            "is_trial": True,
            "trial_duration_days": 14,
            "allow_google_maps": True,  #  ENABLED - Google Maps on Free Trial
            "allow_linkedin": False,
            "allow_facebook": False,
            "lead_generation_limit": 100,  # Super Admin can adjust this
            "email_sending_limit": 100,
            "team_members_limit": 1,
            "campaigns_limit": 2,
            "ai_email_generation": True,
            "ai_response_analysis": False,
            "ai_lead_scoring": False,
            "is_default": True
        },
        {
            "name": "basic",
            "display_name": "Basic",
            "description": "Perfect for small businesses with Google Maps & Facebook scraping",
            "price_monthly": 49.0,
            "price_yearly": 490.0,
            "allow_google_maps": True,  #  ENABLED - Google Maps on Basic
            "allow_linkedin": False,
            "allow_facebook": True,  #  ENABLED - Facebook on Basic
            "lead_generation_limit": 1000,  # Super Admin can adjust this
            "email_sending_limit": 2000,
            "team_members_limit": 3,
            "campaigns_limit": 10,
            "ai_email_generation": True,
            "ai_response_analysis": True,
            "ai_lead_scoring": False
        },
        {
            "name": "pro",
            "display_name": "Pro",
            "description": "For growing teams",
            "price_monthly": 99.0,
            "price_yearly": 990.0,
            "allow_google_maps": True,
            "allow_linkedin": True,
            "allow_facebook": False,
            "lead_generation_limit": 5000,
            "email_sending_limit": 10000,
            "team_members_limit": 10,
            "campaigns_limit": 50,
            "ai_email_generation": True,
            "ai_response_analysis": True,
            "ai_lead_scoring": True,
            "allow_api_access": True
        },
        {
            "name": "enterprise",
            "display_name": "Enterprise",
            "description": "Unlimited power for large organizations",
            "price_monthly": 299.0,
            "price_yearly": 2990.0,
            "allow_google_maps": True,
            "allow_linkedin": True,
            "allow_facebook": True,
            "lead_generation_limit": 50000,
            "email_sending_limit": 100000,
            "team_members_limit": 100,
            "campaigns_limit": 500,
            "ai_email_generation": True,
            "ai_response_analysis": True,
            "ai_lead_scoring": True,
            "allow_api_access": True,
            "allow_webhooks": True,
            "allow_custom_integrations": True,
            "priority_support": True
        }
    ]
    
    created_packages = []
    for pkg_data in default_packages:
        # Check if already exists
        existing = db.query(Package).filter(Package.name == pkg_data["name"]).first()
        if not existing:
            package = Package(**pkg_data)
            db.add(package)
            created_packages.append(pkg_data["name"])
    
    db.commit()
    
    return {
        "success": True,
        "message": f"Created {len(created_packages)} default packages",
        "created": created_packages
    }

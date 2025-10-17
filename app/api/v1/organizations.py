from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.core.security import get_current_user, require_admin
from app.models.user import User
from app.models.organization import Organization
from app.models.associations import UserOrganization, OrganizationRole
from app.schemas.organization import (
    OrganizationCreate, 
    OrganizationUpdate, 
    OrganizationResponse,
    OrganizationWithMembers,
    UserOrganizationResponse
)
from app.schemas.team import AddOrganizationMember

router = APIRouter()

@router.post("/", response_model=OrganizationResponse)
def create_organization(
    organization: OrganizationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new organization. User becomes the owner."""
    
    # Create organization
    db_organization = Organization(**organization.model_dump())
    db.add(db_organization)
    db.commit()
    db.refresh(db_organization)
    
    # Add current user as owner
    user_org = UserOrganization(
        user_id=current_user.id,
        organization_id=db_organization.id,
        role=OrganizationRole.OWNER
    )
    db.add(user_org)
    db.commit()
    
    return db_organization

@router.get("/", response_model=List[OrganizationWithMembers])
def list_organizations(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List organizations where the user is a member."""
    
    # Get organizations where user is a member
    user_orgs = db.query(UserOrganization).filter(
        UserOrganization.user_id == current_user.id,
        UserOrganization.is_active == True
    ).all()
    
    organizations = []
    for user_org in user_orgs:
        org = user_org.organization
        
        # Count members and teams
        member_count = db.query(UserOrganization).filter(
            UserOrganization.organization_id == org.id,
            UserOrganization.is_active == True
        ).count()
        
        team_count = len(org.teams)
        
        org_data = OrganizationWithMembers(
            **org.__dict__,
            member_count=member_count,
            team_count=team_count
        )
        organizations.append(org_data)
    
    return organizations[skip:skip + limit]

@router.get("/{organization_id}", response_model=OrganizationWithMembers)
def get_organization(
    organization_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get organization details."""
    
    # Check if user is member of organization
    user_org = db.query(UserOrganization).filter(
        UserOrganization.user_id == current_user.id,
        UserOrganization.organization_id == organization_id,
        UserOrganization.is_active == True
    ).first()
    
    if not user_org:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not a member of this organization"
        )
    
    organization = user_org.organization
    
    # Count members and teams
    member_count = db.query(UserOrganization).filter(
        UserOrganization.organization_id == organization_id,
        UserOrganization.is_active == True
    ).count()
    
    team_count = len(organization.teams)
    
    return OrganizationWithMembers(
        **organization.__dict__,
        member_count=member_count,
        team_count=team_count
    )

@router.put("/{organization_id}", response_model=OrganizationResponse)
def update_organization(
    organization_id: int,
    organization_update: OrganizationUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update organization. Requires admin role in organization."""
    
    # Check if user is admin or owner of organization
    user_org = db.query(UserOrganization).filter(
        UserOrganization.user_id == current_user.id,
        UserOrganization.organization_id == organization_id,
        UserOrganization.role.in_([OrganizationRole.ADMIN, OrganizationRole.OWNER]),
        UserOrganization.is_active == True
    ).first()
    
    if not user_org:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions to update organization"
        )
    
    organization = user_org.organization
    
    # Update organization
    update_data = organization_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(organization, field, value)
    
    db.commit()
    db.refresh(organization)
    
    return organization

@router.delete("/{organization_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_organization(
    organization_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Soft delete an organization. Requires owner role."""
    
    # Check if user is owner of organization
    user_org = db.query(UserOrganization).filter(
        UserOrganization.user_id == current_user.id,
        UserOrganization.organization_id == organization_id,
        UserOrganization.role == OrganizationRole.OWNER,
        UserOrganization.is_active == True
    ).first()
    
    if not user_org:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only organization owners can delete the organization"
        )
    
    organization = user_org.organization
    
    # Soft delete - mark as inactive
    organization.is_active = False
    db.commit()
    
    return None

@router.post("/{organization_id}/members", response_model=UserOrganizationResponse)
def add_organization_member(
    organization_id: int,
    member_data: AddOrganizationMember,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Add a member to organization. Requires admin role."""
    
    # Check if current user is admin or owner
    user_org = db.query(UserOrganization).filter(
        UserOrganization.user_id == current_user.id,
        UserOrganization.organization_id == organization_id,
        UserOrganization.role.in_([OrganizationRole.ADMIN, OrganizationRole.OWNER]),
        UserOrganization.is_active == True
    ).first()
    
    if not user_org:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions to add members"
        )
    
    # Check if user exists
    user = db.query(User).filter(User.id == member_data.user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Check if user is already a member
    existing_membership = db.query(UserOrganization).filter(
        UserOrganization.user_id == member_data.user_id,
        UserOrganization.organization_id == organization_id
    ).first()
    
    if existing_membership:
        if existing_membership.is_active:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User is already a member of this organization"
            )
        else:
            # Reactivate membership
            existing_membership.is_active = True
            existing_membership.role = member_data.role
            db.commit()
            db.refresh(existing_membership)
            return existing_membership
    
    # Add new membership
    new_membership = UserOrganization(
        user_id=member_data.user_id,
        organization_id=organization_id,
        role=member_data.role
    )
    db.add(new_membership)
    db.commit()
    db.refresh(new_membership)
    
    return new_membership

@router.get("/{organization_id}/members", response_model=List[UserOrganizationResponse])
def list_organization_members(
    organization_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List organization members."""
    
    # Check if user is member of organization
    user_org = db.query(UserOrganization).filter(
        UserOrganization.user_id == current_user.id,
        UserOrganization.organization_id == organization_id,
        UserOrganization.is_active == True
    ).first()
    
    if not user_org:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not a member of this organization"
        )
    
    members = db.query(UserOrganization).filter(
        UserOrganization.organization_id == organization_id,
        UserOrganization.is_active == True
    ).all()
    
    return members


@router.delete("/{organization_id}/members/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_organization_member(
    organization_id: int,
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Remove a member from organization. Requires admin role."""
    
    # Check if current user is admin or owner
    user_org = db.query(UserOrganization).filter(
        UserOrganization.user_id == current_user.id,
        UserOrganization.organization_id == organization_id,
        UserOrganization.role.in_([OrganizationRole.ADMIN, OrganizationRole.OWNER]),
        UserOrganization.is_active == True
    ).first()
    
    if not user_org:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions to remove members"
        )
    
    # Find the membership to remove
    membership = db.query(UserOrganization).filter(
        UserOrganization.user_id == user_id,
        UserOrganization.organization_id == organization_id
    ).first()
    
    if not membership:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Member not found in organization"
        )
    
    # Prevent removing the last owner
    if membership.role == OrganizationRole.OWNER:
        owner_count = db.query(UserOrganization).filter(
            UserOrganization.organization_id == organization_id,
            UserOrganization.role == OrganizationRole.OWNER,
            UserOrganization.is_active == True
        ).count()
        
        if owner_count <= 1:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot remove the last owner of the organization"
            )
    
    # Soft delete - mark as inactive
    membership.is_active = False
    db.commit()
    
    return None


@router.post("/{organization_id}/switch", response_model=OrganizationResponse)
def switch_organization(
    organization_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Switch to a different organization context."""
    
    # Check if user is member of organization
    user_org = db.query(UserOrganization).filter(
        UserOrganization.user_id == current_user.id,
        UserOrganization.organization_id == organization_id,
        UserOrganization.is_active == True
    ).first()
    
    if not user_org:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not a member of this organization"
        )
    
    organization = user_org.organization
    
    # In a real implementation, you might update a session or return a new token
    # For now, just return the organization details
    return organization

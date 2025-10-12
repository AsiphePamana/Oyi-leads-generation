from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.team import Team
from app.models.associations import UserOrganization, UserTeam, OrganizationRole, TeamRole
from app.schemas.team import (
    TeamCreate, 
    TeamUpdate, 
    TeamResponse,
    TeamWithMembers,
    UserTeamResponse,
    AddTeamMember
)

router = APIRouter()

@router.post("/", response_model=TeamResponse)
def create_team(
    team: TeamCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new team. Requires admin role in organization."""
    
    # Check if user is admin or owner of organization
    user_org = db.query(UserOrganization).filter(
        UserOrganization.user_id == current_user.id,
        UserOrganization.organization_id == team.organization_id,
        UserOrganization.role.in_([OrganizationRole.ADMIN, OrganizationRole.OWNER]),
        UserOrganization.is_active == True
    ).first()
    
    if not user_org:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions to create team in this organization"
        )
    
    # Create team
    db_team = Team(**team.model_dump())
    db.add(db_team)
    db.commit()
    db.refresh(db_team)
    
    # Add current user as team lead
    user_team = UserTeam(
        user_id=current_user.id,
        team_id=db_team.id,
        role=TeamRole.TEAM_LEAD
    )
    db.add(user_team)
    db.commit()
    
    return db_team

@router.get("/organization/{organization_id}", response_model=List[TeamWithMembers])
def list_organization_teams(
    organization_id: int,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List teams in an organization."""
    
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
    
    teams = db.query(Team).filter(
        Team.organization_id == organization_id,
        Team.is_active == True
    ).offset(skip).limit(limit).all()
    
    teams_with_members = []
    for team in teams:
        member_count = db.query(UserTeam).filter(
            UserTeam.team_id == team.id,
            UserTeam.is_active == True
        ).count()
        
        team_data = TeamWithMembers(
            **team.__dict__,
            member_count=member_count
        )
        teams_with_members.append(team_data)
    
    return teams_with_members

@router.get("/{team_id}", response_model=TeamWithMembers)
def get_team(
    team_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get team details."""
    
    team = db.query(Team).filter(Team.id == team_id).first()
    if not team:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Team not found"
        )
    
    # Check if user is member of organization or team
    user_org = db.query(UserOrganization).filter(
        UserOrganization.user_id == current_user.id,
        UserOrganization.organization_id == team.organization_id,
        UserOrganization.is_active == True
    ).first()
    
    if not user_org:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not a member of this organization"
        )
    
    member_count = db.query(UserTeam).filter(
        UserTeam.team_id == team_id,
        UserTeam.is_active == True
    ).count()
    
    return TeamWithMembers(
        **team.__dict__,
        member_count=member_count
    )

@router.put("/{team_id}", response_model=TeamResponse)
def update_team(
    team_id: int,
    team_update: TeamUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update team. Requires team lead role or organization admin."""
    
    team = db.query(Team).filter(Team.id == team_id).first()
    if not team:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Team not found"
        )
    
    # Check if user is team lead
    user_team = db.query(UserTeam).filter(
        UserTeam.user_id == current_user.id,
        UserTeam.team_id == team_id,
        UserTeam.role == TeamRole.TEAM_LEAD,
        UserTeam.is_active == True
    ).first()
    
    # Or check if user is organization admin
    user_org = db.query(UserOrganization).filter(
        UserOrganization.user_id == current_user.id,
        UserOrganization.organization_id == team.organization_id,
        UserOrganization.role.in_([OrganizationRole.ADMIN, OrganizationRole.OWNER]),
        UserOrganization.is_active == True
    ).first()
    
    if not user_team and not user_org:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions to update team"
        )
    
    # Update team
    update_data = team_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(team, field, value)
    
    db.commit()
    db.refresh(team)
    
    return team

@router.post("/{team_id}/members", response_model=UserTeamResponse)
def add_team_member(
    team_id: int,
    member_data: AddTeamMember,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Add a member to team. Requires team lead role or organization admin."""
    
    team = db.query(Team).filter(Team.id == team_id).first()
    if not team:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Team not found"
        )
    
    # Check permissions (team lead or org admin)
    user_team = db.query(UserTeam).filter(
        UserTeam.user_id == current_user.id,
        UserTeam.team_id == team_id,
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
            detail="Insufficient permissions to add team members"
        )
    
    # Check if user exists and is member of organization
    user = db.query(User).filter(User.id == member_data.user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    user_org_member = db.query(UserOrganization).filter(
        UserOrganization.user_id == member_data.user_id,
        UserOrganization.organization_id == team.organization_id,
        UserOrganization.is_active == True
    ).first()
    
    if not user_org_member:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User must be a member of the organization first"
        )
    
    # Check if user is already a team member
    existing_membership = db.query(UserTeam).filter(
        UserTeam.user_id == member_data.user_id,
        UserTeam.team_id == team_id
    ).first()
    
    if existing_membership:
        if existing_membership.is_active:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User is already a member of this team"
            )
        else:
            # Reactivate membership
            existing_membership.is_active = True
            existing_membership.role = member_data.role
            db.commit()
            db.refresh(existing_membership)
            return existing_membership
    
    # Add new team membership
    new_membership = UserTeam(
        user_id=member_data.user_id,
        team_id=team_id,
        role=member_data.role
    )
    db.add(new_membership)
    db.commit()
    db.refresh(new_membership)
    
    return new_membership

@router.get("/{team_id}/members", response_model=List[UserTeamResponse])
def list_team_members(
    team_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List team members."""
    
    team = db.query(Team).filter(Team.id == team_id).first()
    if not team:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Team not found"
        )
    
    # Check if user is member of organization
    user_org = db.query(UserOrganization).filter(
        UserOrganization.user_id == current_user.id,
        UserOrganization.organization_id == team.organization_id,
        UserOrganization.is_active == True
    ).first()
    
    if not user_org:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not a member of this organization"
        )
    
    members = db.query(UserTeam).filter(
        UserTeam.team_id == team_id,
        UserTeam.is_active == True
    ).all()
    
    return members

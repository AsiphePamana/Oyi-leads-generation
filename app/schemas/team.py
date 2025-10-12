from pydantic import BaseModel, ConfigDict
from typing import Optional, List
from datetime import datetime
from app.models.associations import TeamRole, OrganizationRole

class TeamBase(BaseModel):
    name: str
    description: Optional[str] = None

class TeamCreate(TeamBase):
    organization_id: int

class TeamUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None

class TeamResponse(TeamBase):
    id: int
    organization_id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

class TeamWithMembers(TeamResponse):
    member_count: int

class UserTeamResponse(BaseModel):
    id: int
    user_id: int
    team_id: int
    role: TeamRole
    is_active: bool
    joined_at: datetime

    model_config = ConfigDict(from_attributes=True)

class AddTeamMember(BaseModel):
    user_id: int
    role: TeamRole = TeamRole.MEMBER

class AddOrganizationMember(BaseModel):
    user_id: int
    role: OrganizationRole = OrganizationRole.MEMBER

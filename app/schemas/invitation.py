from pydantic import BaseModel, EmailStr, ConfigDict
from typing import Optional
from datetime import datetime
from app.models.invitation import InvitationType, InvitationStatus
from app.models.associations import OrganizationRole, TeamRole

class InvitationBase(BaseModel):
    email: EmailStr
    message: Optional[str] = None

class OrganizationInvitationCreate(InvitationBase):
    organization_id: int
    role: OrganizationRole = OrganizationRole.MEMBER

class TeamInvitationCreate(InvitationBase):
    team_id: int
    role: TeamRole = TeamRole.MEMBER

class InvitationResponse(BaseModel):
    id: int
    token: str
    email: str
    invitation_type: InvitationType
    status: InvitationStatus
    invited_by_user_id: int
    organization_id: Optional[int] = None
    team_id: Optional[int] = None
    organization_role: Optional[str] = None
    team_role: Optional[str] = None
    message: Optional[str] = None
    created_at: datetime
    expires_at: datetime
    accepted_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)

class InvitationAccept(BaseModel):
    token: str
    password: Optional[str] = None  # For new users who need to set password

class InvitationListResponse(BaseModel):
    id: int
    email: str
    invitation_type: InvitationType
    status: InvitationStatus
    organization_name: Optional[str] = None
    team_name: Optional[str] = None
    invited_by_name: Optional[str] = None
    created_at: datetime
    expires_at: datetime

    model_config = ConfigDict(from_attributes=True)

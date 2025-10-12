from pydantic import BaseModel, ConfigDict
from typing import Optional, List
from datetime import datetime
from app.models.associations import OrganizationRole

class OrganizationBase(BaseModel):
    name: str
    description: Optional[str] = None
    website: Optional[str] = None

class OrganizationCreate(OrganizationBase):
    pass

class OrganizationUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    website: Optional[str] = None
    is_active: Optional[bool] = None

class OrganizationResponse(OrganizationBase):
    id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

class OrganizationWithMembers(OrganizationResponse):
    member_count: int
    team_count: int

class UserOrganizationResponse(BaseModel):
    id: int
    user_id: int
    organization_id: int
    role: OrganizationRole
    is_active: bool
    joined_at: datetime

    model_config = ConfigDict(from_attributes=True)

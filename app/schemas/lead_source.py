from pydantic import BaseModel, ConfigDict, Field
from typing import Optional
from datetime import datetime
from app.models.lead_source import SourceType

class LeadSourceBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    type: SourceType
    description: Optional[str] = None
    is_active: bool = True
    tracking_code: Optional[str] = Field(None, max_length=50)
    cost_per_lead: Optional[int] = Field(None, ge=0)  # In cents
    monthly_cost: Optional[int] = Field(None, ge=0)  # In cents

class LeadSourceCreate(LeadSourceBase):
    organization_id: int

class LeadSourceUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    type: Optional[SourceType] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None
    tracking_code: Optional[str] = Field(None, max_length=50)
    cost_per_lead: Optional[int] = Field(None, ge=0)
    monthly_cost: Optional[int] = Field(None, ge=0)

class LeadSourceResponse(LeadSourceBase):
    id: int
    organization_id: int
    total_leads: int
    qualified_leads: int
    conversion_rate: int
    created_at: datetime
    updated_at: datetime
    created_by_user_id: int
    
    # Computed properties
    conversion_percentage: Optional[float] = None

    model_config = ConfigDict(from_attributes=True)

class LeadSourceStats(BaseModel):
    """Lead source statistics"""
    id: int
    name: str
    type: SourceType
    total_leads: int
    qualified_leads: int
    conversion_percentage: float
    cost_per_lead: Optional[int] = None
    total_cost: Optional[int] = None
    roi: Optional[float] = None  # Return on investment

    model_config = ConfigDict(from_attributes=True)

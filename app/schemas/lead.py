from pydantic import BaseModel, EmailStr, ConfigDict, Field
from typing import Optional, List
from datetime import datetime
from decimal import Decimal
from app.models.lead import LeadStatus, LeadPriority, EmailOutreachStatus

class LeadBase(BaseModel):
    first_name: str = Field(..., min_length=1, max_length=100)
    last_name: str = Field(default="", max_length=100)  # Allow empty for business leads
    email: Optional[EmailStr] = None  # Email is optional - phone numbers are valuable too!
    phone: Optional[str] = Field(None, max_length=20)
    company: Optional[str] = Field(None, max_length=200)
    job_title: Optional[str] = Field(None, max_length=150)
    
    status: LeadStatus = LeadStatus.NEW
    email_outreach_status: EmailOutreachStatus = EmailOutreachStatus.NEW
    priority: LeadPriority = LeadPriority.MEDIUM
    estimated_value: Optional[Decimal] = Field(None, ge=0)
    
    source_id: Optional[int] = None
    source_details: Optional[str] = None
    
    team_id: Optional[int] = None
    assigned_to_user_id: Optional[int] = None
    
    is_qualified: bool = False
    qualification_notes: Optional[str] = None
    
    preferred_contact_method: Optional[str] = Field(None, max_length=50)
    timezone: Optional[str] = Field(None, max_length=50)
    best_contact_time: Optional[str] = Field(None, max_length=100)
    
    lead_score: int = Field(0, ge=0, le=100)
    next_follow_up_at: Optional[datetime] = None
    
    website: Optional[str] = Field(None, max_length=255)
    linkedin_profile: Optional[str] = Field(None, max_length=255)
    notes: Optional[str] = None
    tags: Optional[str] = None
    
    # Location and business info
    address: Optional[str] = None
    city: Optional[str] = Field(None, max_length=100)
    industry: Optional[str] = Field(None, max_length=200)

class LeadCreate(LeadBase):
    organization_id: int

class LeadUpdate(BaseModel):
    first_name: Optional[str] = Field(None, min_length=1, max_length=100)
    last_name: Optional[str] = Field(None, max_length=100)  # Allow empty for business leads
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, max_length=20)
    company: Optional[str] = Field(None, max_length=200)
    job_title: Optional[str] = Field(None, max_length=150)
    
    status: Optional[LeadStatus] = None
    email_outreach_status: Optional[EmailOutreachStatus] = None
    priority: Optional[LeadPriority] = None
    estimated_value: Optional[Decimal] = Field(None, ge=0)
    
    source_id: Optional[int] = None
    source_details: Optional[str] = None
    
    team_id: Optional[int] = None
    assigned_to_user_id: Optional[int] = None
    
    is_qualified: Optional[bool] = None
    qualification_notes: Optional[str] = None
    
    preferred_contact_method: Optional[str] = Field(None, max_length=50)
    timezone: Optional[str] = Field(None, max_length=50)
    best_contact_time: Optional[str] = Field(None, max_length=100)
    
    lead_score: Optional[int] = Field(None, ge=0, le=100)
    next_follow_up_at: Optional[datetime] = None
    
    website: Optional[str] = Field(None, max_length=255)
    linkedin_profile: Optional[str] = Field(None, max_length=255)
    notes: Optional[str] = None
    tags: Optional[str] = None
    
    # Location and business info
    address: Optional[str] = None
    city: Optional[str] = Field(None, max_length=100)
    industry: Optional[str] = Field(None, max_length=200)

class LeadResponse(LeadBase):
    id: int
    organization_id: int
    
    last_contacted_at: Optional[datetime] = None
    is_active: bool
    created_at: datetime
    updated_at: datetime
    created_by_user_id: int
    
    # Computed properties
    full_name: Optional[str] = None
    is_hot_lead: Optional[bool] = None
    days_since_created: Optional[int] = None
    days_since_last_contact: Optional[int] = None

    model_config = ConfigDict(from_attributes=True)

class LeadListItem(BaseModel):
    """Simplified lead model for list views"""
    id: int
    first_name: str
    last_name: str
    email: Optional[str] = None  # Email is optional
    phone: Optional[str] = None
    company: Optional[str] = None
    job_title: Optional[str] = None
    status: LeadStatus
    email_outreach_status: EmailOutreachStatus
    priority: LeadPriority
    lead_score: int
    estimated_value: Optional[Decimal] = None
    assigned_to_user_id: Optional[int] = None
    created_at: datetime
    last_contacted_at: Optional[datetime] = None
    
    # Location and business info
    address: Optional[str] = None
    city: Optional[str] = None
    industry: Optional[str] = None
    
    # Related data
    assigned_to_name: Optional[str] = None
    source_name: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)

class LeadStats(BaseModel):
    """Lead statistics for dashboard"""
    total_leads: int = 0
    new_leads: int = 0
    qualified_leads: int = 0
    hot_leads: int = 0
    leads_this_month: int = 0
    conversion_rate: float = 0.0
    average_lead_score: float = 0.0
    total_estimated_value: Decimal = Decimal('0.00')

class LeadFilters(BaseModel):
    """Filters for lead queries"""
    status: Optional[List[LeadStatus]] = None
    email_outreach_status: Optional[List[EmailOutreachStatus]] = None
    priority: Optional[List[LeadPriority]] = None
    assigned_to_user_id: Optional[int] = None
    team_id: Optional[int] = None
    source_id: Optional[int] = None
    is_qualified: Optional[bool] = None
    min_score: Optional[int] = Field(None, ge=0, le=100)
    max_score: Optional[int] = Field(None, ge=0, le=100)
    created_after: Optional[datetime] = None
    created_before: Optional[datetime] = None
    search: Optional[str] = None  # Search in name, email, company

class BulkLeadUpdate(BaseModel):
    """Bulk update operations"""
    lead_ids: List[int]
    status: Optional[LeadStatus] = None
    priority: Optional[LeadPriority] = None
    assigned_to_user_id: Optional[int] = None
    team_id: Optional[int] = None
    tags: Optional[str] = None

class LeadListResponse(BaseModel):
    """Response model for leads list endpoint"""
    leads: List[LeadResponse]
    total: int
    page: int
    pages: int
    has_next: bool
    has_prev: bool
    limit: int

    model_config = ConfigDict(from_attributes=True)

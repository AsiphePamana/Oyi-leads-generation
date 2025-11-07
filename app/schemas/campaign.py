from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from app.models.campaign import CampaignStatus, CampaignType


class CampaignBase(BaseModel):
    """Base campaign schema"""
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    campaign_type: CampaignType = CampaignType.ONE_TIME
    email_template_id: Optional[int] = None
    subject: Optional[str] = None  # Direct subject (when no template)
    body: Optional[str] = None     # Direct body (when no template)
    scheduled_at: Optional[datetime] = None
    target_lead_ids: Optional[str] = None  # JSON array of lead IDs
    lead_filters: Optional[str] = None     # JSON object with filter criteria
    send_immediately: bool = False
    batch_size: int = Field(50, ge=1, le=1000)
    batch_delay_minutes: int = Field(5, ge=1, le=60)


class CampaignCreate(CampaignBase):
    """Schema for creating campaigns"""
    organization_id: int
    
    @validator('name')
    def validate_name(cls, v):
        if not v or not v.strip():
            raise ValueError('Campaign name cannot be empty')
        return v.strip()
    
    @validator('body')
    def validate_email_content(cls, v, values):
        """Ensure either template OR subject+body is provided"""
        email_template_id = values.get('email_template_id')
        subject = values.get('subject')
        
        # If no template, must have subject and body
        if not email_template_id:
            if not subject or not subject.strip():
                raise ValueError('Subject is required when not using a template')
            if not v or not v.strip():
                raise ValueError('Body is required when not using a template')
        
        return v
    
    @validator('scheduled_at')
    def validate_scheduled_at(cls, v, values):
        if not values.get('send_immediately') and v is None:
            raise ValueError('Scheduled time is required when not sending immediately')
        if values.get('send_immediately') and v is not None:
            raise ValueError('Cannot set scheduled time when sending immediately')
        if v and v <= datetime.now():
            raise ValueError('Scheduled time must be in the future')
        return v


class CampaignUpdate(BaseModel):
    """Schema for updating campaigns"""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    campaign_type: Optional[CampaignType] = None
    email_template_id: Optional[int] = None
    scheduled_at: Optional[datetime] = None
    target_lead_ids: Optional[str] = None
    lead_filters: Optional[str] = None
    send_immediately: Optional[bool] = None
    batch_size: Optional[int] = Field(None, ge=1, le=1000)
    batch_delay_minutes: Optional[int] = Field(None, ge=1, le=60)
    status: Optional[CampaignStatus] = None
    
    @validator('name')
    def validate_name(cls, v):
        if v is not None and (not v or not v.strip()):
            raise ValueError('Campaign name cannot be empty')
        return v.strip() if v else v


class ValidationSummary(BaseModel):
    """Email validation summary for campaign creation"""
    total_selected: int = 0
    valid_emails: int = 0
    skipped_no_email: int = 0
    skipped_invalid: int = 0
    will_send_to: int = 0


class CampaignResponse(CampaignBase):
    """Schema for campaign responses"""
    id: int
    status: CampaignStatus
    created_by_id: int
    organization_id: int
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    # Email validation summary (only for newly created campaigns)
    validation_summary: Optional[ValidationSummary] = None
    
    # Statistics
    total_recipients: int = 0
    emails_sent: int = 0
    emails_failed: int = 0
    emails_delivered: int = 0
    emails_opened: int = 0
    emails_clicked: int = 0
    emails_bounced: int = 0
    emails_unsubscribed: int = 0
    
    # Calculated rates
    delivery_rate: float = 0.0
    open_rate: float = 0.0
    click_rate: float = 0.0
    bounce_rate: float = 0.0
    unsubscribe_rate: float = 0.0
    
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    @validator('status', pre=True, always=True)
    def serialize_status(cls, v):
        """Ensure status is returned as string value, not enum object"""
        if isinstance(v, CampaignStatus):
            return v.value
        return v
    
    class Config:
        from_attributes = True
        use_enum_values = True


class CampaignList(BaseModel):
    """Schema for campaign list responses"""
    campaigns: List[CampaignResponse]
    total: int
    page: int
    per_page: int
    pages: int


class CampaignStats(BaseModel):
    """Schema for campaign statistics"""
    campaign_id: int
    campaign_name: str
    status: CampaignStatus
    
    # Email metrics
    total_recipients: int
    emails_sent: int
    emails_failed: int
    emails_delivered: int
    emails_opened: int
    emails_clicked: int
    emails_bounced: int
    emails_unsubscribed: int
    
    # Performance rates
    delivery_rate: float
    open_rate: float
    click_rate: float
    bounce_rate: float
    unsubscribe_rate: float
    
    # Timeline
    created_at: datetime
    started_at: Optional[datetime]
    completed_at: Optional[datetime]


class CampaignPreview(BaseModel):
    """Schema for campaign preview"""
    campaign_id: int
    email_template_id: Optional[int] = None
    subject: str
    html_content: Optional[str]
    text_content: Optional[str]
    estimated_recipients: int
    target_leads: List[Dict[str, Any]]  # Sample of target leads


class CampaignAction(BaseModel):
    """Schema for campaign actions (start, pause, resume, cancel)"""
    action: str = Field(..., pattern="^(start|pause|resume|cancel)$")
    reason: Optional[str] = None

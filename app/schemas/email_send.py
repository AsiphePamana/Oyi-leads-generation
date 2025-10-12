from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from app.models.email_send import EmailStatus


class EmailSendBase(BaseModel):
    """Base email send schema"""
    campaign_id: int
    lead_id: int
    recipient_email: str = Field(..., pattern=r'^[^@]+@[^@]+\.[^@]+$')
    recipient_name: Optional[str] = None
    subject: str = Field(..., min_length=1, max_length=500)
    html_content: Optional[str] = None
    text_content: Optional[str] = None


class EmailSendCreate(EmailSendBase):
    """Schema for creating email sends"""
    pass


class EmailSendUpdate(BaseModel):
    """Schema for updating email sends"""
    status: Optional[EmailStatus] = None
    error_message: Optional[str] = None
    provider_message_id: Optional[str] = None
    provider_response: Optional[str] = None


class EmailSendResponse(EmailSendBase):
    """Schema for email send responses"""
    id: int
    tracking_id: str
    status: EmailStatus
    
    # Timestamps
    queued_at: Optional[datetime] = None
    sent_at: Optional[datetime] = None
    delivered_at: Optional[datetime] = None
    opened_at: Optional[datetime] = None
    first_clicked_at: Optional[datetime] = None
    bounced_at: Optional[datetime] = None
    unsubscribed_at: Optional[datetime] = None
    
    # Metrics
    open_count: int = 0
    click_count: int = 0
    
    # Error handling
    error_message: Optional[str] = None
    retry_count: int = 0
    max_retries: int = 3
    
    # Provider info
    provider_message_id: Optional[str] = None
    provider_response: Optional[str] = None
    
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class EmailSendList(BaseModel):
    """Schema for email send list responses"""
    email_sends: List[EmailSendResponse]
    total: int
    page: int
    per_page: int
    pages: int


class EmailSendStats(BaseModel):
    """Schema for email send statistics"""
    total_sends: int
    pending: int
    queued: int
    sending: int
    sent: int
    delivered: int
    opened: int
    clicked: int
    bounced: int
    failed: int
    unsubscribed: int
    
    # Rates
    delivery_rate: float
    open_rate: float
    click_rate: float
    bounce_rate: float
    unsubscribe_rate: float


class EmailTrackingEvent(BaseModel):
    """Schema for email tracking events"""
    tracking_id: str
    event_type: str
    timestamp: datetime
    user_agent: Optional[str] = None
    ip_address: Optional[str] = None
    clicked_url: Optional[str] = None

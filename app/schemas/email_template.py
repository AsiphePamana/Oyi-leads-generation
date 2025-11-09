from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from app.models.email_template import TemplateType


class AttachmentMetadata(BaseModel):
    """Schema for attachment metadata"""
    filename: str
    path: str
    size: int
    content_type: str
    uploaded_at: Optional[str] = None


class EmailTemplateBase(BaseModel):
    """Base email template schema"""
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    template_type: TemplateType = TemplateType.CUSTOM
    subject: str = Field(..., min_length=1, max_length=500)
    html_content: Optional[str] = None
    text_content: Optional[str] = None
    variables: Optional[str] = None  # JSON string of available variables
    attachments: Optional[List[Dict[str, Any]]] = None  # List of attachment metadata
    is_active: bool = True
    is_default: bool = False


class EmailTemplateCreate(EmailTemplateBase):
    """Schema for creating email templates"""
    organization_id: int
    
    @validator('subject')
    def validate_subject(cls, v):
        if not v or not v.strip():
            raise ValueError('Subject cannot be empty')
        return v.strip()
    
    @validator('html_content', 'text_content')
    def validate_content(cls, v):
        if v is not None:
            return v.strip() if v.strip() else None
        return v


class EmailTemplateUpdate(BaseModel):
    """Schema for updating email templates"""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    template_type: Optional[TemplateType] = None
    subject: Optional[str] = Field(None, min_length=1, max_length=500)
    html_content: Optional[str] = None
    text_content: Optional[str] = None
    variables: Optional[str] = None
    attachments: Optional[List[Dict[str, Any]]] = None
    is_active: Optional[bool] = None
    is_default: Optional[bool] = None
    
    @validator('subject')
    def validate_subject(cls, v):
        if v is not None and (not v or not v.strip()):
            raise ValueError('Subject cannot be empty')
        return v.strip() if v else v


class EmailTemplateResponse(EmailTemplateBase):
    """Schema for email template responses"""
    id: int
    created_by_id: int
    organization_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class EmailTemplateList(BaseModel):
    """Schema for email template list responses"""
    templates: List[EmailTemplateResponse]
    total: int
    page: int
    per_page: int
    pages: int


class EmailTemplateVariables(BaseModel):
    """Schema for template variable suggestions"""
    lead_variables: List[str] = [
        "first_name", "last_name", "full_name", "email", "phone",
        "company", "job_title", "estimated_value"
    ]
    organization_variables: List[str] = [
        "organization_name", "organization_website"
    ]
    user_variables: List[str] = [
        "sender_first_name", "sender_last_name", "sender_full_name", "sender_email"
    ]
    custom_variables: List[str] = [
        "current_date", "current_time", "unsubscribe_link", "tracking_pixel"
    ]

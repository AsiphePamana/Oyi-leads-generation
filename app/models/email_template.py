from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey, Enum as SQLEnum, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from enum import Enum

from app.core.database import Base


class TemplateType(str, Enum):
    """Email template types"""
    COLD_OUTREACH = "cold_outreach"
    FOLLOW_UP = "follow_up"
    MEETING_REQUEST = "meeting_request"
    THANK_YOU = "thank_you"
    NURTURE = "nurture"
    PROMOTIONAL = "promotional"
    CUSTOM = "custom"


class EmailTemplate(Base):
    """Email template model for campaign emails"""
    __tablename__ = "email_templates"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text)
    template_type = Column(SQLEnum(TemplateType), nullable=False, default=TemplateType.CUSTOM)
    
    # Email content
    subject = Column(String(500), nullable=False)
    html_content = Column(Text)
    text_content = Column(Text)
    
    # Template variables (JSON string of available variables)
    variables = Column(Text)  # JSON: ["first_name", "company", "position", etc.]
    
    # Attachments (JSON array of attachment metadata)
    attachments = Column(JSON)  # JSON: [{"filename": "doc.pdf", "path": "/uploads/...", "size": 12345, "type": "application/pdf"}]
    
    # Ownership and organization
    created_by_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)
    
    # Status and settings
    is_active = Column(Boolean, default=True)
    is_default = Column(Boolean, default=False)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    created_by = relationship("User", back_populates="email_templates")
    organization = relationship("Organization", back_populates="email_templates")
    campaigns = relationship("Campaign", back_populates="email_template")
    
    def __repr__(self):
        return f"<EmailTemplate(id={self.id}, name='{self.name}', type='{self.template_type}')>"

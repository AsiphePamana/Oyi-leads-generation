"""
Contact and Enterprise Inquiry API endpoints
"""

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from app.core.email import email_service
from app.core.config import settings
from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

from app.core.database import get_db
from app.core.permissions import get_current_user
from app.models.user import User

router = APIRouter()


class EnterpriseInquiryRequest(BaseModel):
    """Enterprise package inquiry form data"""
    package_name: str
    companyName: str
    industry: str
    companySize: str
    teamMembers: str
    leadVolume: str
    emailVolume: str
    contactName: str
    contactEmail: EmailStr
    phone: Optional[str] = None
    additionalRequirements: Optional[str] = None


@router.post("/enterprise-inquiry")
async def submit_enterprise_inquiry(
    request: EnterpriseInquiryRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Handle Enterprise package inquiry form submissions
    Sends email to sales team with inquiry details
    """
    
    try:
        # Send email to sales team (from config)
        email_sent = email_service.send_enterprise_inquiry(
            # Sales team emails from config
            to_emails=[settings.SALES_EMAIL],
            cc_emails=settings.admin_notification_emails_list,
            
            # Form data
            package_name=request.package_name,
            company_name=request.companyName,
            industry=request.industry,
            company_size=request.companySize,
            team_members=request.teamMembers,
            lead_volume=request.leadVolume,
            email_volume=request.emailVolume,
            contact_name=request.contactName,
            contact_email=request.contactEmail,
            phone=request.phone,
            additional_requirements=request.additionalRequirements,
            
            # Submitter info
            submitted_by_user_id=current_user.id,
            submitted_by_email=current_user.email
        )
        
        if not email_sent:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to send inquiry email. Please try again or contact {settings.SALES_CONTACT_EMAIL} directly."
            )
        
        # Send confirmation email to user
        email_service.send_enterprise_inquiry_confirmation(
            to_email=request.contactEmail,
            contact_name=request.contactName,
            company_name=request.companyName
        )
        
        return {
            "success": True,
            "message": "Your inquiry has been sent to our sales team. We'll get back to you within 24 hours.",
            "inquiry_details": {
                "package": request.package_name,
                "company": request.companyName,
                "contact_email": request.contactEmail,
                "submitted_at": datetime.utcnow().isoformat()
            }
        }
        
    except Exception as e:
        print(f"Error processing enterprise inquiry: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Error processing inquiry: {str(e)}"
        )

"""
AI Email Generation API
Generate personalized emails using AI
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional, List
from pydantic import BaseModel

from app.core.database import get_db
from app.core.permissions import get_current_user
from app.models.user import User
from app.models.lead import Lead
from app.services.ai_email_service import ai_email_service

router = APIRouter()


class EmailGenerationRequest(BaseModel):
    """Request to generate an email"""
    lead_id: int
    campaign_goal: str = "introduce_service"  # introduce_service, schedule_meeting, offer_demo
    tone: str = "professional"  # professional, casual, friendly, formal
    company_name: Optional[str] = None
    company_description: Optional[str] = None
    value_proposition: Optional[str] = None


class FollowUpRequest(BaseModel):
    """Request to generate a follow-up email"""
    lead_id: int
    previous_email: str
    days_since_last: int = 3
    tone: str = "professional"


class EmailAnalysisRequest(BaseModel):
    """Request to analyze an email response"""
    email_content: str
    original_email: str


class EmailVariationsRequest(BaseModel):
    """Request to generate email variations"""
    subject: str
    body: str
    num_variations: int = 3


@router.post("/ai/generate-email")
async def generate_email(
    request: EmailGenerationRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Generate a personalized email for a lead using AI
    
    Args:
        request: Email generation parameters
        
    Returns:
        Generated email with subject and body
    """
    
    # Get lead
    lead = db.query(Lead).filter(
        Lead.id == request.lead_id,
        Lead.organization_id == current_user.organization_id
    ).first()
    
    if not lead:
        raise HTTPException(
            status_code=404,
            detail="Lead not found"
        )
    
    # Prepare lead data
    lead_data = {
        "contact_name": lead.contact_name,
        "company": lead.company,
        "industry": lead.industry,
        "website": lead.website,
        "address": lead.address
    }
    
    # Prepare company info
    company_info = None
    if request.company_name:
        company_info = {
            "name": request.company_name,
            "description": request.company_description,
            "value_proposition": request.value_proposition
        }
    
    # Generate email
    result = ai_email_service.generate_cold_email(
        lead_data=lead_data,
        campaign_goal=request.campaign_goal,
        tone=request.tone,
        company_info=company_info
    )
    
    if not result.get("success"):
        raise HTTPException(
            status_code=500,
            detail=result.get("error", "Failed to generate email")
        )
    
    return {
        "success": True,
        "lead_id": lead.id,
        "lead_name": lead.contact_name or lead.company,
        "subject": result["subject"],
        "body": result["body"],
        "call_to_action": result.get("call_to_action"),
        "personalization_notes": result.get("personalization_notes"),
        "tokens_used": result.get("tokens_used"),
        "model": result.get("model")
    }


@router.post("/ai/generate-follow-up")
async def generate_follow_up(
    request: FollowUpRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Generate a follow-up email for a lead
    
    Args:
        request: Follow-up generation parameters
        
    Returns:
        Generated follow-up email
    """
    
    # Get lead
    lead = db.query(Lead).filter(
        Lead.id == request.lead_id,
        Lead.organization_id == current_user.organization_id
    ).first()
    
    if not lead:
        raise HTTPException(
            status_code=404,
            detail="Lead not found"
        )
    
    # Prepare lead data
    lead_data = {
        "contact_name": lead.contact_name,
        "company": lead.company,
        "industry": lead.industry
    }
    
    # Generate follow-up
    result = ai_email_service.generate_follow_up_email(
        lead_data=lead_data,
        previous_email=request.previous_email,
        days_since_last=request.days_since_last,
        tone=request.tone
    )
    
    if not result.get("success"):
        raise HTTPException(
            status_code=500,
            detail=result.get("error", "Failed to generate follow-up")
        )
    
    return {
        "success": True,
        "lead_id": lead.id,
        "subject": result["subject"],
        "body": result["body"],
        "call_to_action": result.get("call_to_action"),
        "tokens_used": result.get("tokens_used")
    }


@router.post("/ai/analyze-response")
async def analyze_response(
    request: EmailAnalysisRequest,
    current_user: User = Depends(get_current_user)
):
    """
    Analyze an email response using AI
    
    Args:
        request: Email content to analyze
        
    Returns:
        Analysis with sentiment, intent, and suggested actions
    """
    
    result = ai_email_service.analyze_email_response(
        email_content=request.email_content,
        original_email=request.original_email
    )
    
    if not result.get("success"):
        raise HTTPException(
            status_code=500,
            detail=result.get("error", "Failed to analyze response")
        )
    
    return {
        "success": True,
        "sentiment": result.get("sentiment"),
        "interest_level": result.get("interest_level"),
        "intent": result.get("intent"),
        "key_points": result.get("key_points", []),
        "suggested_action": result.get("suggested_action"),
        "urgency": result.get("urgency"),
        "summary": result.get("summary"),
        "tokens_used": result.get("tokens_used")
    }


@router.post("/ai/generate-variations")
async def generate_variations(
    request: EmailVariationsRequest,
    current_user: User = Depends(get_current_user)
):
    """
    Generate multiple variations of an email for A/B testing
    
    Args:
        request: Base email to create variations from
        
    Returns:
        List of email variations
    """
    
    base_email = {
        "subject": request.subject,
        "body": request.body
    }
    
    variations = ai_email_service.generate_email_variations(
        base_email=base_email,
        num_variations=request.num_variations
    )
    
    if not variations:
        raise HTTPException(
            status_code=500,
            detail="Failed to generate variations"
        )
    
    return {
        "success": True,
        "variations": variations,
        "count": len(variations)
    }


@router.get("/ai/email-templates")
async def get_email_templates(
    current_user: User = Depends(get_current_user)
):
    """
    Get available email templates and goals
    
    Returns:
        List of available templates and customization options
    """
    
    return {
        "campaign_goals": [
            {
                "id": "introduce_service",
                "name": "Introduce Service",
                "description": "Introduce your service/product to the lead"
            },
            {
                "id": "schedule_meeting",
                "name": "Schedule Meeting",
                "description": "Request a meeting or call"
            },
            {
                "id": "offer_demo",
                "name": "Offer Demo",
                "description": "Offer a free demo or trial"
            },
            {
                "id": "share_content",
                "name": "Share Content",
                "description": "Share valuable content or insights"
            },
            {
                "id": "request_referral",
                "name": "Request Referral",
                "description": "Ask for a referral or introduction"
            }
        ],
        "tones": [
            {
                "id": "professional",
                "name": "Professional",
                "description": "Business-like but warm"
            },
            {
                "id": "casual",
                "name": "Casual",
                "description": "Conversational and relaxed"
            },
            {
                "id": "friendly",
                "name": "Friendly",
                "description": "Approachable and warm"
            },
            {
                "id": "formal",
                "name": "Formal",
                "description": "Very professional and respectful"
            },
            {
                "id": "enthusiastic",
                "name": "Enthusiastic",
                "description": "Energetic and exciting"
            }
        ]
    }


@router.post("/ai/batch-generate")
async def batch_generate_emails(
    lead_ids: List[int],
    campaign_goal: str = "introduce_service",
    tone: str = "professional",
    company_name: Optional[str] = None,
    company_description: Optional[str] = None,
    value_proposition: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Generate emails for multiple leads at once
    
    Args:
        lead_ids: List of lead IDs
        campaign_goal: Email goal
        tone: Email tone
        company_name: Company name
        company_description: Company description
        value_proposition: Value proposition
        
    Returns:
        List of generated emails
    """
    
    # Limit batch size
    if len(lead_ids) > 50:
        raise HTTPException(
            status_code=400,
            detail="Maximum 50 leads per batch"
        )
    
    # Get leads
    leads = db.query(Lead).filter(
        Lead.id.in_(lead_ids),
        Lead.organization_id == current_user.organization_id
    ).all()
    
    if not leads:
        raise HTTPException(
            status_code=404,
            detail="No leads found"
        )
    
    # Prepare company info
    company_info = None
    if company_name:
        company_info = {
            "name": company_name,
            "description": company_description,
            "value_proposition": value_proposition
        }
    
    # Generate emails for each lead
    results = []
    for lead in leads:
        lead_data = {
            "contact_name": lead.contact_name,
            "company": lead.company,
            "industry": lead.industry,
            "website": lead.website,
            "address": lead.address
        }
        
        result = ai_email_service.generate_cold_email(
            lead_data=lead_data,
            campaign_goal=campaign_goal,
            tone=tone,
            company_info=company_info
        )
        
        if result.get("success"):
            results.append({
                "lead_id": lead.id,
                "lead_name": lead.contact_name or lead.company,
                "subject": result["subject"],
                "body": result["body"],
                "success": True
            })
        else:
            results.append({
                "lead_id": lead.id,
                "lead_name": lead.contact_name or lead.company,
                "success": False,
                "error": result.get("error")
            })
    
    return {
        "success": True,
        "total": len(lead_ids),
        "generated": len([r for r in results if r["success"]]),
        "failed": len([r for r in results if not r["success"]]),
        "results": results
    }

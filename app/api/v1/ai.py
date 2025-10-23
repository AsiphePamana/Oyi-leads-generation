from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.lead import Lead
from app.models.organization import Organization
from app.services.ai_service import AIService
from app.services.quota_service import QuotaService

router = APIRouter()
ai_service = AIService()


# Request/Response Models
class EmailGenerationRequest(BaseModel):
    """Request for AI email generation"""
    lead_id: int
    tone: str = Field(default="professional", description="Email tone: professional, casual, friendly")
    purpose: str = Field(default="cold_outreach", description="Email purpose: cold_outreach, follow_up, meeting_request")
    key_points: Optional[List[str]] = Field(default=None, description="Key points to include")
    company_info: Optional[str] = Field(default=None, description="Your company information")


class EmailGenerationResponse(BaseModel):
    """Response from AI email generation"""
    subject: str
    body: str
    html_body: Optional[str] = None
    tone: str
    estimated_read_time: int  # seconds
    personalization_score: float  # 0-100


class SubjectLineRequest(BaseModel):
    """Request for subject line generation"""
    email_body: str
    tone: str = Field(default="professional")
    count: int = Field(default=5, ge=1, le=10, description="Number of variants to generate")


class SubjectLineResponse(BaseModel):
    """Response with subject line variants"""
    subject_lines: List[Dict[str, Any]]  # [{subject, predicted_open_rate, score}]


class ResponseAnalysisRequest(BaseModel):
    """Request for email response analysis"""
    response_text: str
    original_email: Optional[str] = None


class ResponseAnalysisResponse(BaseModel):
    """Response analysis result"""
    sentiment: str  # positive, neutral, negative
    intent: str  # interested, not_interested, meeting_request, question, objection
    confidence: float  # 0-1
    key_points: List[str]
    suggested_action: str
    suggested_reply: Optional[str] = None


class LeadScoringRequest(BaseModel):
    """Request for AI lead scoring"""
    lead_id: int


class LeadScoringResponse(BaseModel):
    """Lead scoring result"""
    score: int  # 0-100
    confidence: float  # 0-1
    factors: Dict[str, Any]  # Scoring factors
    recommendation: str
    priority: str  # hot, warm, cold
    suggested_approach: str


# API Endpoints

@router.post("/generate-email", response_model=EmailGenerationResponse)
async def generate_email(
    request: EmailGenerationRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Generate personalized email content using AI"""
    
    if not ai_service.is_available():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="AI service is not available. Please configure OpenAI API key."
        )
    
    # Check rate limits
    rate_check = ai_service.check_rate_limit(current_user.id)
    if not rate_check.get("allowed", False):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Rate limit exceeded: {rate_check.get('reason', 'Too many requests')}"
        )
    
    # Get lead information
    lead = db.query(Lead).filter(Lead.id == request.lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    
    # Prepare lead info
    lead_info = {
        "first_name": lead.first_name,
        "last_name": lead.last_name,
        "email": lead.email,
        "company": lead.company,
        "job_title": lead.job_title,
        "industry": lead.industry,
        "phone": lead.phone,
        "estimated_value": lead.estimated_value
    }
    
    # Generate email
    try:
        result = await ai_service.generate_email_content(
            lead_info=lead_info,
            tone=request.tone,
            purpose=request.purpose,
            key_points=request.key_points or [],
            company_info=request.company_info or ""
        )
        
        return EmailGenerationResponse(
            subject=result.get("subject", ""),
            body=result.get("body", ""),
            html_body=result.get("html_body"),
            tone=request.tone,
            estimated_read_time=result.get("estimated_read_time", 60),
            personalization_score=result.get("personalization_score", 75.0)
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate email: {str(e)}"
        )


@router.post("/generate-subject-lines", response_model=SubjectLineResponse)
async def generate_subject_lines(
    request: SubjectLineRequest,
    current_user: User = Depends(get_current_user)
):
    """Generate multiple subject line variants with predicted open rates"""
    
    if not ai_service.is_available():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="AI service is not available"
        )
    
    # Check rate limits
    rate_check = ai_service.check_rate_limit(current_user.id)
    if not rate_check.get("allowed", False):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Rate limit exceeded"
        )
    
    try:
        # Generate subject lines using AI
        prompt = f"""Generate {request.count} compelling email subject lines for the following email body.
Tone: {request.tone}

Email body:
{request.email_body[:500]}

For each subject line, provide:
1. The subject line text
2. Predicted open rate (percentage)
3. Brief explanation of why it would work

Format as JSON array."""

        response = await ai_service.client.ChatCompletion.acreate(
            model=ai_service.model,
            messages=[
                {"role": "system", "content": "You are an expert email marketer specializing in subject line optimization."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.8,
            max_tokens=1000
        )
        
        content = response.choices[0].message.content
        
        # Parse response (simplified - you'd want better parsing)
        subject_lines = []
        lines = content.strip().split('\n')
        for line in lines:
            if line.strip() and not line.startswith('[') and not line.startswith(']'):
                subject_lines.append({
                    "subject": line.strip(),
                    "predicted_open_rate": 25.0,  # Placeholder
                    "score": 80.0
                })
        
        return SubjectLineResponse(subject_lines=subject_lines[:request.count])
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate subject lines: {str(e)}"
        )


@router.post("/analyze-response", response_model=ResponseAnalysisResponse)
async def analyze_response(
    request: ResponseAnalysisRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Analyze email response and classify intent"""
    
    # Check if user has access to AI Response Analysis
    quota_service = QuotaService(db)
    if not quota_service.check_feature_access(current_user, "ai_response_analysis"):
        raise HTTPException(
            status_code=403,
            detail={
                "message": "AI Response Analysis is only available in Pro and Enterprise plans.",
                "feature": "ai_response_analysis",
                "upgrade_required": True,
                "action": "Upgrade to Pro or Enterprise to access AI Response Analysis"
            }
        )
    
    if not ai_service.is_available():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="AI service is not available"
        )
    
    # Check rate limits
    rate_check = ai_service.check_rate_limit(current_user.id)
    if not rate_check.get("allowed", False):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Rate limit exceeded"
        )
    
    try:
        result = await ai_service.analyze_email_response(
            response_text=request.response_text,
            original_email=request.original_email
        )
        
        return ResponseAnalysisResponse(
            sentiment=result.get("sentiment", "neutral"),
            intent=result.get("intent", "unknown"),
            confidence=result.get("confidence", 0.5),
            key_points=result.get("key_points", []),
            suggested_action=result.get("suggested_action", "Review manually"),
            suggested_reply=result.get("suggested_reply")
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to analyze response: {str(e)}"
        )


@router.post("/score-lead", response_model=LeadScoringResponse)
async def score_lead(
    request: LeadScoringRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Calculate AI-powered lead score"""
    
    # Check if user has access to AI Lead Scoring
    quota_service = QuotaService(db)
    if not quota_service.check_feature_access(current_user, "ai_lead_scoring"):
        raise HTTPException(
            status_code=403,
            detail={
                "message": "AI Lead Scoring is only available in the Enterprise plan.",
                "feature": "ai_lead_scoring",
                "upgrade_required": True,
                "action": "Upgrade to Enterprise to access AI Lead Scoring"
            }
        )
    
    if not ai_service.is_available():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="AI service is not available"
        )
    
    # Check rate limits
    rate_check = ai_service.check_rate_limit(current_user.id)
    if not rate_check.get("allowed", False):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Rate limit exceeded"
        )
    
    # Get lead
    lead = db.query(Lead).filter(Lead.id == request.lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    
    # Prepare lead data
    lead_data = {
        "company": lead.company,
        "job_title": lead.job_title,
        "industry": lead.industry,
        "estimated_value": lead.estimated_value,
        "lead_source": lead.source,
        "status": lead.status
    }
    
    try:
        result = await ai_service.calculate_lead_score(lead_data)
        
        # Update lead score in database
        lead.score = result.get("score", 50)
        db.commit()
        
        return LeadScoringResponse(
            score=result.get("score", 50),
            confidence=result.get("confidence", 0.7),
            factors=result.get("factors", {}),
            recommendation=result.get("recommendation", ""),
            priority=result.get("priority", "warm"),
            suggested_approach=result.get("suggested_approach", "")
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to score lead: {str(e)}"
        )


@router.post("/improve-email")
async def improve_email(
    subject: str,
    body: str,
    current_user: User = Depends(get_current_user)
):
    """Improve existing email content"""
    
    if not ai_service.is_available():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="AI service is not available"
        )
    
    # Check rate limits
    rate_check = ai_service.check_rate_limit(current_user.id)
    if not rate_check.get("allowed", False):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Rate limit exceeded"
        )
    
    try:
        prompt = f"""Improve this email to make it more engaging and effective:

Subject: {subject}

Body:
{body}

Provide:
1. Improved subject line
2. Improved body
3. List of improvements made
4. Estimated improvement in engagement"""

        response = await ai_service.client.ChatCompletion.acreate(
            model=ai_service.model,
            messages=[
                {"role": "system", "content": "You are an expert email copywriter."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=1500
        )
        
        content = response.choices[0].message.content
        
        return {
            "improved_content": content,
            "original_subject": subject,
            "original_body": body
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to improve email: {str(e)}"
        )


@router.get("/status")
async def get_ai_status(current_user: User = Depends(get_current_user)):
    """Get AI service status and configuration"""
    
    return {
        "available": ai_service.is_available(),
        "model": ai_service.model if ai_service.is_available() else None,
        "features": {
            "email_generation": True,
            "subject_optimization": True,
            "response_analysis": True,
            "lead_scoring": True,
            "personalization": True
        },
        "rate_limits": {
            "per_minute": 60,
            "per_hour": 1000,
            "per_day": 10000
        }
    }

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from typing import List, Optional
from datetime import datetime, timedelta, timezone
from pydantic import BaseModel

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.email_send import EmailSend, EmailStatus
from app.models.campaign import Campaign
from app.workers.followup_tasks import send_followup_email, schedule_followup, get_followup_stats

router = APIRouter()


class FollowUpRequest(BaseModel):
    email_send_id: int
    followup_number: int


@router.get("/stats")
async def get_stats(
    campaign_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get follow-up statistics for current user"""
    
    # Get stats from Celery task
    result = get_followup_stats.delay(
        campaign_id=campaign_id,
        user_id=current_user.id
    ).get(timeout=10)
    
    if not result.get("success"):
        raise HTTPException(status_code=500, detail=result.get("error", "Failed to get stats"))
    
    # Calculate additional stats
    query = db.query(Campaign).filter(Campaign.created_by_id == current_user.id)
    if campaign_id:
        query = query.filter(Campaign.id == campaign_id)
    
    campaigns = query.all()
    
    total_followup_1 = sum(c.followup_1_sent or 0 for c in campaigns)
    total_followup_2 = sum(c.followup_2_sent or 0 for c in campaigns)
    total_responses = sum(c.emails_opened or 0 for c in campaigns)
    total_sent = sum(c.emails_sent or 0 for c in campaigns)
    
    response_rate = (total_responses / total_sent * 100) if total_sent > 0 else 0
    
    return {
        "total_emails": result["total_emails"],
        "needing_first_followup": result["needing_first_followup"],
        "needing_second_followup": result["needing_second_followup"],
        "followup_1_sent": total_followup_1,
        "followup_2_sent": total_followup_2,
        "response_rate_after_followup": response_rate
    }


@router.get("/pending")
async def get_pending_followups(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get list of pending follow-ups"""
    
    now = datetime.now(timezone.utc)
    first_followup_cutoff = now - timedelta(days=4)
    second_followup_cutoff = now - timedelta(days=11)
    
    # Get user's campaigns
    user_campaigns = db.query(Campaign.id).filter(
        Campaign.created_by_id == current_user.id
    ).all()
    campaign_ids = [c.id for c in user_campaigns]
    
    # Get email sends needing follow-ups
    email_sends = db.query(EmailSend).join(Campaign).filter(
        EmailSend.campaign_id.in_(campaign_ids),
        EmailSend.status.in_([EmailStatus.SENT, EmailStatus.DELIVERED]),
        EmailSend.sent_at.isnot(None),
        EmailSend.opened_at.is_(None)
    ).all()
    
    # Format response
    result = []
    for email_send in email_sends:
        days_since_sent = (now - email_send.sent_at).days if email_send.sent_at else 0
        
        # Determine follow-up status
        if days_since_sent >= 11:
            followup_status = 'pending_second'
        elif days_since_sent >= 4:
            followup_status = 'pending_first'
        else:
            continue  # Not ready for follow-up yet
        
        campaign = db.query(Campaign).filter(Campaign.id == email_send.campaign_id).first()
        
        result.append({
            "id": email_send.id,
            "recipient_email": email_send.recipient_email,
            "recipient_name": email_send.recipient_name,
            "subject": email_send.subject,
            "sent_at": email_send.sent_at.isoformat() if email_send.sent_at else None,
            "status": email_send.status.value,
            "campaign_id": email_send.campaign_id,
            "campaign_name": campaign.name if campaign else "Unknown",
            "days_since_sent": days_since_sent,
            "followup_status": followup_status
        })
    
    return {"email_sends": result, "total": len(result)}


@router.post("/send-now")
async def send_followup_now(
    request: FollowUpRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Manually trigger a follow-up email"""
    
    # Verify email send belongs to user
    email_send = db.query(EmailSend).join(Campaign).filter(
        EmailSend.id == request.email_send_id,
        Campaign.created_by_id == current_user.id
    ).first()
    
    if not email_send:
        raise HTTPException(status_code=404, detail="Email send not found")
    
    # Send follow-up via Celery
    result = send_followup_email.delay(
        email_send_id=request.email_send_id,
        followup_number=request.followup_number
    ).get(timeout=30)
    
    if not result.get("success"):
        raise HTTPException(
            status_code=500,
            detail=result.get("error", "Failed to send follow-up")
        )
    
    return {
        "success": True,
        "message": f"Follow-up #{request.followup_number} sent successfully",
        "email_send_id": request.email_send_id
    }


@router.post("/schedule")
async def schedule_followup_email(
    email_send_id: int,
    followup_number: int,
    days_delay: int = 4,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Schedule a follow-up email"""
    
    # Verify email send belongs to user
    email_send = db.query(EmailSend).join(Campaign).filter(
        EmailSend.id == email_send_id,
        Campaign.created_by_id == current_user.id
    ).first()
    
    if not email_send:
        raise HTTPException(status_code=404, detail="Email send not found")
    
    # Schedule via Celery
    result = schedule_followup.delay(
        email_send_id=email_send_id,
        followup_number=followup_number,
        days_delay=days_delay
    ).get(timeout=10)
    
    return result


@router.delete("/{email_send_id}")
async def cancel_followup(
    email_send_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Cancel pending follow-ups for an email"""
    
    # Verify email send belongs to user
    email_send = db.query(EmailSend).join(Campaign).filter(
        EmailSend.id == email_send_id,
        Campaign.created_by_id == current_user.id
    ).first()
    
    if not email_send:
        raise HTTPException(status_code=404, detail="Email send not found")
    
    # Mark as responded to prevent follow-ups
    email_send.status = EmailStatus.OPENED
    db.commit()
    
    return {
        "success": True,
        "message": "Follow-ups cancelled",
        "email_send_id": email_send_id
    }

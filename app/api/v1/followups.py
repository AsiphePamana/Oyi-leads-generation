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
from app.models.followup import FollowUp, FollowUpStatus, FollowUpType
from app.models.lead import Lead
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
    
    # Get user's campaigns
    query = db.query(Campaign).filter(Campaign.created_by_id == current_user.id)
    if campaign_id:
        query = query.filter(Campaign.id == campaign_id)
    
    campaigns = query.all()
    campaign_ids = [c.id for c in campaigns]
    
    # Calculate stats directly from database
    now = datetime.now(timezone.utc)
    first_followup_cutoff = now - timedelta(days=4)
    second_followup_cutoff = now - timedelta(days=11)
    
    # Count emails needing follow-ups
    if campaign_ids:
        total_emails = db.query(EmailSend).filter(
            EmailSend.campaign_id.in_(campaign_ids),
            EmailSend.status.in_([EmailStatus.SENT, EmailStatus.DELIVERED])
        ).count()
        
        needing_first = db.query(EmailSend).filter(
            EmailSend.campaign_id.in_(campaign_ids),
            EmailSend.status.in_([EmailStatus.SENT, EmailStatus.DELIVERED]),
            EmailSend.sent_at <= first_followup_cutoff,
            EmailSend.sent_at > second_followup_cutoff,
            EmailSend.opened_at.is_(None)
        ).count()
        
        needing_second = db.query(EmailSend).filter(
            EmailSend.campaign_id.in_(campaign_ids),
            EmailSend.status.in_([EmailStatus.SENT, EmailStatus.DELIVERED]),
            EmailSend.sent_at <= second_followup_cutoff,
            EmailSend.opened_at.is_(None)
        ).count()
    else:
        total_emails = 0
        needing_first = 0
        needing_second = 0
    
    # Calculate campaign stats
    total_responses = sum(c.emails_opened or 0 for c in campaigns)
    total_sent = sum(c.emails_sent or 0 for c in campaigns)
    
    # Count actual followups from FollowUp table
    if campaign_ids:
        total_followup_1 = db.query(FollowUp).filter(
            FollowUp.campaign_id.in_(campaign_ids),
            FollowUp.followup_type == FollowUpType.FIRST,
            FollowUp.status == FollowUpStatus.SENT
        ).count()
        
        total_followup_2 = db.query(FollowUp).filter(
            FollowUp.campaign_id.in_(campaign_ids),
            FollowUp.followup_type == FollowUpType.SECOND,
            FollowUp.status == FollowUpStatus.SENT
        ).count()
        
        # Count pending follow-ups
        pending_first = db.query(FollowUp).filter(
            FollowUp.campaign_id.in_(campaign_ids),
            FollowUp.followup_type == FollowUpType.FIRST,
            FollowUp.status == FollowUpStatus.SCHEDULED
        ).count()
        
        pending_second = db.query(FollowUp).filter(
            FollowUp.campaign_id.in_(campaign_ids),
            FollowUp.followup_type == FollowUpType.SECOND,
            FollowUp.status == FollowUpStatus.SCHEDULED
        ).count()
    else:
        total_followup_1 = 0
        total_followup_2 = 0
        pending_first = 0
        pending_second = 0
    
    response_rate = (total_responses / total_sent * 100) if total_sent > 0 else 0
    
    return {
        "total_emails": total_sent,
        "needing_first_followup": pending_first,
        "needing_second_followup": pending_second,
        "followup_1_sent": total_followup_1,
        "followup_2_sent": total_followup_2,
        "response_rate_after_followup": response_rate
    }


@router.get("/pending")
async def get_pending_followups(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get list of pending follow-ups from FollowUp table"""
    
    now = datetime.now(timezone.utc)
    
    # Get pending follow-ups for current user
    followups = db.query(FollowUp).join(Lead).join(Campaign).filter(
        FollowUp.user_id == current_user.id,
        FollowUp.status == FollowUpStatus.SCHEDULED,
        FollowUp.scheduled_at <= now + timedelta(days=7)  # Show follow-ups due in next 7 days
    ).order_by(FollowUp.scheduled_at.asc()).all()
    
    # Format response
    result = []
    for followup in followups:
        lead = db.query(Lead).filter(Lead.id == followup.lead_id).first()
        campaign = db.query(Campaign).filter(Campaign.id == followup.campaign_id).first()
        
        days_until_due = (followup.scheduled_at - now).days
        
        # Map followup_type to followup_status for frontend compatibility
        if followup.followup_type == FollowUpType.FIRST:
            followup_status = "pending_first"
        elif followup.followup_type == FollowUpType.SECOND:
            followup_status = "pending_second"
        else:
            followup_status = "completed"
        
        # Calculate days_since_sent (negative days_until_due means overdue)
        days_since_sent = abs(days_until_due) if days_until_due < 0 else 0
        
        result.append({
            "id": followup.id,
            "followup_type": followup.followup_type.value,
            "followup_number": followup.followup_number,
            "status": followup.status.value,
            "followup_status": followup_status,  # Add this for frontend
            "recipient_email": lead.email if lead else "Unknown",
            "recipient_name": lead.full_name if lead else "Unknown",
            "subject": followup.subject,
            "sent_at": followup.scheduled_at.isoformat(),  # Frontend expects sent_at
            "scheduled_at": followup.scheduled_at.isoformat(),
            "days_until_due": days_until_due,
            "days_since_sent": days_since_sent,  # Add this for frontend
            "campaign_id": followup.campaign_id,
            "campaign_name": campaign.name if campaign else "Unknown",
            "lead_id": followup.lead_id
        })
    
    return {"email_sends": result, "followups": result, "total": len(result)}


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

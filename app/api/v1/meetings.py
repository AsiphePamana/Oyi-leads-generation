from fastapi import APIRouter, Depends, HTTPException, Request, Header
from sqlalchemy.orm import Session
from typing import Optional, List
from pydantic import BaseModel, EmailStr
from datetime import datetime

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.lead import Lead
from app.models.email_send import EmailSend
from app.services.calendly_service import calendly_service

router = APIRouter()


class MeetingScheduleRequest(BaseModel):
    """Request to create a meeting scheduling link"""
    lead_id: int
    event_type_uri: Optional[str] = None


class WebhookEvent(BaseModel):
    """Calendly webhook event"""
    event: str
    payload: dict


@router.get("/status")
async def get_calendly_status(current_user: User = Depends(get_current_user)):
    """Get Calendly integration status"""
    
    if not calendly_service.is_available():
        return {
            "configured": False,
            "message": "Calendly API key not configured"
        }
    
    # Test connection
    user_info = calendly_service.get_user_info()
    
    if user_info.get("success"):
        return {
            "configured": True,
            "user": user_info.get("data", {}).get("resource", {})
        }
    else:
        return {
            "configured": False,
            "error": user_info.get("error")
        }


@router.get("/event-types")
async def get_event_types(current_user: User = Depends(get_current_user)):
    """Get available Calendly event types"""
    
    if not calendly_service.is_available():
        raise HTTPException(
            status_code=503,
            detail="Calendly not configured"
        )
    
    result = calendly_service.get_event_types()
    
    if not result.get("success"):
        raise HTTPException(
            status_code=500,
            detail=result.get("error", "Failed to get event types")
        )
    
    return result


@router.post("/create-link")
async def create_scheduling_link(
    request: MeetingScheduleRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a personalized Calendly scheduling link for a lead"""
    
    if not calendly_service.is_available():
        raise HTTPException(
            status_code=503,
            detail="Calendly not configured. Please add CALENDLY_API_KEY to environment."
        )
    
    # Get lead
    lead = db.query(Lead).filter(
        Lead.id == request.lead_id,
        Lead.organization_id == current_user.organization_id
    ).first()
    
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    
    # Create scheduling link
    result = calendly_service.create_scheduling_link(
        lead_email=lead.email,
        lead_name=f"{lead.first_name} {lead.last_name}".strip() or lead.email,
        event_type_uri=request.event_type_uri
    )
    
    if not result.get("success"):
        raise HTTPException(
            status_code=500,
            detail=result.get("error", "Failed to create scheduling link")
        )
    
    return {
        "success": True,
        "lead_id": lead.id,
        "lead_name": f"{lead.first_name} {lead.last_name}",
        "scheduling_url": result["scheduling_url"],
        "event_name": result.get("event_name"),
        "duration": result.get("duration")
    }


@router.get("/scheduled-events")
async def get_scheduled_events(
    invitee_email: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get scheduled meetings"""
    
    if not calendly_service.is_available():
        raise HTTPException(status_code=503, detail="Calendly not configured")
    
    result = calendly_service.get_scheduled_events(invitee_email=invitee_email)
    
    if not result.get("success"):
        raise HTTPException(
            status_code=500,
            detail=result.get("error", "Failed to get scheduled events")
        )
    
    return result


@router.post("/webhook")
async def handle_calendly_webhook(
    request: Request,
    signature: Optional[str] = Header(None, alias="Calendly-Webhook-Signature"),
    db: Session = Depends(get_db)
):
    """
    Handle Calendly webhooks
    
    Webhook events:
    - invitee.created: Meeting scheduled
    - invitee.canceled: Meeting cancelled
    """
    
    # Get raw body for signature verification
    body = await request.body()
    payload_str = body.decode()
    
    # Verify signature
    if signature and not calendly_service.verify_webhook_signature(payload_str, signature):
        raise HTTPException(status_code=401, detail="Invalid webhook signature")
    
    # Parse webhook data
    try:
        data = await request.json()
        event_type = data.get("event")
        payload = data.get("payload", {})
        
        # Handle different event types
        if event_type == "invitee.created":
            # Meeting was scheduled
            invitee = payload.get("invitee", {})
            event = payload.get("event", {})
            
            invitee_email = invitee.get("email")
            event_start = event.get("start_time")
            event_end = event.get("end_time")
            
            # Find lead by email
            lead = db.query(Lead).filter(Lead.email == invitee_email).first()
            
            if lead:
                # Update lead status
                lead.status = "meeting_scheduled"
                lead.notes = (lead.notes or "") + f"\n\nMeeting scheduled: {event_start}"
                db.commit()
                
                # TODO: Send notification to user
                # TODO: Create meeting record in database
            
            return {
                "success": True,
                "event": "invitee.created",
                "message": "Meeting scheduled",
                "invitee_email": invitee_email
            }
        
        elif event_type == "invitee.canceled":
            # Meeting was cancelled
            invitee = payload.get("invitee", {})
            invitee_email = invitee.get("email")
            
            # Find lead and update status
            lead = db.query(Lead).filter(Lead.email == invitee_email).first()
            
            if lead:
                lead.status = "contacted"
                lead.notes = (lead.notes or "") + f"\n\nMeeting cancelled: {datetime.now()}"
                db.commit()
            
            return {
                "success": True,
                "event": "invitee.canceled",
                "message": "Meeting cancelled",
                "invitee_email": invitee_email
            }
        
        else:
            # Unknown event type
            return {
                "success": True,
                "event": event_type,
                "message": "Event received but not processed"
            }
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing webhook: {str(e)}"
        )


@router.post("/cancel-event")
async def cancel_meeting(
    event_uri: str,
    reason: Optional[str] = None,
    current_user: User = Depends(get_current_user)
):
    """Cancel a scheduled meeting"""
    
    if not calendly_service.is_available():
        raise HTTPException(status_code=503, detail="Calendly not configured")
    
    result = calendly_service.cancel_event(event_uri, reason)
    
    if not result.get("success"):
        raise HTTPException(
            status_code=500,
            detail=result.get("error", "Failed to cancel event")
        )
    
    return result


@router.post("/setup-webhook")
async def setup_webhook(
    webhook_url: str,
    current_user: User = Depends(get_current_user)
):
    """Set up Calendly webhook (admin only)"""
    
    # TODO: Add admin check
    
    if not calendly_service.is_available():
        raise HTTPException(status_code=503, detail="Calendly not configured")
    
    # Subscribe to relevant events
    events = [
        "invitee.created",
        "invitee.canceled"
    ]
    
    result = calendly_service.create_webhook(webhook_url, events)
    
    if not result.get("success"):
        raise HTTPException(
            status_code=500,
            detail=result.get("error", "Failed to create webhook")
        )
    
    return result

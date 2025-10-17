"""
Webhook Handlers for External Services
Calendly, payment processors, etc.
"""

from fastapi import APIRouter, Request, HTTPException, status, Header
from sqlalchemy.orm import Session
from typing import Optional
import logging
import json

from app.core.database import get_db
from app.services.calendly_service import calendly_service
from app.models.meeting import Meeting, MeetingStatus
from app.models.lead import Lead, LeadStatus
from app.models.email_response import EmailResponse

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/calendly")
async def calendly_webhook(
    request: Request,
    calendly_webhook_signature: Optional[str] = Header(None)
):
    """
    Handle Calendly webhook events
    
    Events:
    - invitee.created: Meeting scheduled
    - invitee.canceled: Meeting canceled
    """
    try:
        # Get raw body for signature verification
        body = await request.body()
        payload_str = body.decode('utf-8')
        
        # Verify webhook signature
        if calendly_webhook_signature:
            is_valid = calendly_service.verify_webhook_signature(
                payload_str,
                calendly_webhook_signature
            )
            
            if not is_valid:
                logger.warning("Invalid Calendly webhook signature")
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid webhook signature"
                )
        
        # Parse payload
        payload = json.loads(payload_str)
        event_type = payload.get('event')
        
        logger.info(f"Received Calendly webhook: {event_type}")
        
        # Handle different event types
        if event_type == 'invitee.created':
            return await handle_meeting_scheduled(payload)
        elif event_type == 'invitee.canceled':
            return await handle_meeting_canceled(payload)
        else:
            logger.info(f"Unhandled Calendly event type: {event_type}")
            return {"status": "ignored", "event": event_type}
        
    except json.JSONDecodeError as e:
        logger.error(f"Invalid JSON in webhook payload: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid JSON payload"
        )
    except Exception as e:
        logger.error(f"Error processing Calendly webhook: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Webhook processing error: {str(e)}"
        )


async def handle_meeting_scheduled(payload: dict) -> dict:
    """
    Handle meeting scheduled event
    
    Args:
        payload: Calendly webhook payload
        
    Returns:
        Response dict
    """
    db = next(get_db())
    
    try:
        # Extract event data
        event_data = payload.get('payload', {})
        event_uri = event_data.get('uri', '')
        event_name = event_data.get('name', '')
        start_time = event_data.get('start_time')
        end_time = event_data.get('end_time')
        location = event_data.get('location', {})
        
        # Extract invitee data
        invitee_data = event_data.get('invitee', {}) or event_data.get('email', {})
        invitee_email = invitee_data.get('email', '')
        invitee_name = invitee_data.get('name', '')
        
        if not invitee_email:
            logger.warning("No invitee email in webhook payload")
            return {"status": "error", "message": "No invitee email"}
        
        logger.info(f"Meeting scheduled: {invitee_email} at {start_time}")
        
        # Find lead by email
        lead = db.query(Lead).filter(
            Lead.email == invitee_email.lower()
        ).first()
        
        if not lead:
            logger.warning(f"Lead not found for email: {invitee_email}")
            # Create meeting anyway for tracking
            lead_id = None
        else:
            lead_id = lead.id
            
            # Update lead status
            lead.status = LeadStatus.MEETING_SCHEDULED
            lead.last_contacted = datetime.utcnow()
            db.commit()
        
        # Check if meeting already exists
        existing_meeting = db.query(Meeting).filter(
            Meeting.calendly_event_uri == event_uri
        ).first()
        
        if existing_meeting:
            logger.info(f"Meeting already exists: {event_uri}")
            return {"status": "duplicate", "meeting_id": existing_meeting.id}
        
        # Create meeting record
        meeting = Meeting(
            lead_id=lead_id,
            calendly_event_uri=event_uri,
            title=event_name,
            scheduled_at=datetime.fromisoformat(start_time.replace('Z', '+00:00')) if start_time else None,
            end_time=datetime.fromisoformat(end_time.replace('Z', '+00:00')) if end_time else None,
            location_type=location.get('type', 'unknown'),
            location_details=location.get('location', ''),
            invitee_email=invitee_email,
            invitee_name=invitee_name,
            status=MeetingStatus.SCHEDULED
        )
        
        db.add(meeting)
        db.commit()
        db.refresh(meeting)
        
        logger.info(f"Meeting created: ID {meeting.id}")
        
        # Send real-time notification to user
        if lead:
            from app.services.notification_service import NotificationService
            await NotificationService.notify_meeting_scheduled(
                user_id=lead.assigned_to_user_id or lead.organization.owner_id,
                lead_name=invitee_name,
                meeting_time=start_time
            )
        
        # TODO: Send confirmation email to lead
        
        return {
            "status": "success",
            "meeting_id": meeting.id,
            "lead_id": lead_id,
            "scheduled_at": start_time
        }
        
    except Exception as e:
        logger.error(f"Error handling meeting scheduled: {e}")
        db.rollback()
        return {"status": "error", "message": str(e)}
    
    finally:
        db.close()


async def handle_meeting_canceled(payload: dict) -> dict:
    """
    Handle meeting canceled event
    
    Args:
        payload: Calendly webhook payload
        
    Returns:
        Response dict
    """
    db = next(get_db())
    
    try:
        # Extract event data
        event_data = payload.get('payload', {})
        event_uri = event_data.get('uri', '')
        canceler_type = event_data.get('canceler_type', 'unknown')
        
        logger.info(f"Meeting canceled: {event_uri} by {canceler_type}")
        
        # Find meeting
        meeting = db.query(Meeting).filter(
            Meeting.calendly_event_uri == event_uri
        ).first()
        
        if not meeting:
            logger.warning(f"Meeting not found: {event_uri}")
            return {"status": "not_found", "event_uri": event_uri}
        
        # Update meeting status
        meeting.status = MeetingStatus.CANCELED
        meeting.canceled_at = datetime.utcnow()
        meeting.canceled_by = canceler_type
        
        # Update lead status if exists
        if meeting.lead_id:
            lead = db.query(Lead).filter(Lead.id == meeting.lead_id).first()
            if lead:
                lead.status = LeadStatus.CONTACTED
        
        db.commit()
        
        logger.info(f"Meeting canceled: ID {meeting.id}")
        
        # Send real-time notification to user
        if meeting.lead_id:
            lead = db.query(Lead).filter(Lead.id == meeting.lead_id).first()
            if lead:
                from app.services.notification_service import NotificationService
                await NotificationService.notify_meeting_canceled(
                    user_id=lead.assigned_to_user_id or lead.organization.owner_id,
                    lead_name=meeting.invitee_name
                )
        
        return {
            "status": "success",
            "meeting_id": meeting.id,
            "canceled_by": canceler_type
        }
        
    except Exception as e:
        logger.error(f"Error handling meeting canceled: {e}")
        db.rollback()
        return {"status": "error", "message": str(e)}
    
    finally:
        db.close()


@router.get("/calendly/test")
async def test_calendly_webhook():
    """Test endpoint to verify webhook is accessible"""
    return {
        "status": "ok",
        "message": "Calendly webhook endpoint is accessible",
        "endpoint": "/api/v1/webhooks/calendly"
    }


# Import datetime at the top
from datetime import datetime

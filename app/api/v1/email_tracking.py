from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from typing import List, Optional
import base64
from datetime import datetime, timezone

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.email_send import EmailSend, EmailStatus
from app.models.email_event import EmailEvent, EventType
from app.models.campaign import Campaign
from app.schemas.email_send import EmailSendResponse, EmailSendList, EmailTrackingEvent

router = APIRouter()

# 1x1 transparent pixel for email open tracking
TRACKING_PIXEL = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg=="
)


@router.get("/open/{tracking_id}")
async def track_email_open(
    tracking_id: str,
    request: Request,
    db: Session = Depends(get_db)
):
    """Track email open event via tracking pixel"""
    
    # Find email send record
    email_send = db.query(EmailSend).filter(EmailSend.tracking_id == tracking_id).first()
    
    if email_send:
        # Update email send status if not already opened
        if email_send.status in [EmailStatus.SENT, EmailStatus.DELIVERED]:
            email_send.mark_opened()
            
            # Update campaign statistics
            campaign = db.query(Campaign).filter(Campaign.id == email_send.campaign_id).first()
            if campaign:
                campaign.emails_opened += 1
                campaign.calculate_rates()
        
        # Create tracking event
        event = EmailEvent(
            email_send_id=email_send.id,
            event_type=EventType.OPENED,
            user_agent=request.headers.get("User-Agent"),
            ip_address=request.client.host,
            event_data=f'{{"timestamp": "{datetime.now(timezone.utc).isoformat()}"}}'
        )
        
        db.add(event)
        db.commit()
    
    # Return 1x1 transparent pixel
    return Response(
        content=TRACKING_PIXEL,
        media_type="image/png",
        headers={
            "Cache-Control": "no-cache, no-store, must-revalidate",
            "Pragma": "no-cache",
            "Expires": "0"
        }
    )


@router.get("/click/{tracking_id}")
async def track_email_click(
    tracking_id: str,
    request: Request,
    db: Session = Depends(get_db),
    url: str = Query(..., description="Original URL to redirect to")
):
    """Track email click event and redirect to original URL"""
    
    # Find email send record
    email_send = db.query(EmailSend).filter(EmailSend.tracking_id == tracking_id).first()
    
    if email_send:
        # Update email send status
        email_send.mark_clicked()
        
        # Update campaign statistics
        campaign = db.query(Campaign).filter(Campaign.id == email_send.campaign_id).first()
        if campaign:
            campaign.emails_clicked += 1
            campaign.calculate_rates()
        
        # Create tracking event
        event = EmailEvent(
            email_send_id=email_send.id,
            event_type=EventType.CLICKED,
            user_agent=request.headers.get("User-Agent"),
            ip_address=request.client.host,
            clicked_url=url,
            event_data=f'{{"url": "{url}", "timestamp": "{datetime.now(timezone.utc).isoformat()}"}}'
        )
        
        db.add(event)
        db.commit()
    
    # Redirect to original URL
    return RedirectResponse(url=url, status_code=302)


@router.get("/unsubscribe/{tracking_id}")
async def unsubscribe_email(
    tracking_id: str,
    request: Request,
    db: Session = Depends(get_db)
):
    """Handle email unsubscribe"""
    
    # Find email send record
    email_send = db.query(EmailSend).filter(EmailSend.tracking_id == tracking_id).first()
    
    if not email_send:
        raise HTTPException(status_code=404, detail="Email tracking record not found")
    
    # Update email send status
    email_send.status = EmailStatus.UNSUBSCRIBED
    email_send.unsubscribed_at = datetime.now(timezone.utc)
    
    # Update campaign statistics
    campaign = db.query(Campaign).filter(Campaign.id == email_send.campaign_id).first()
    if campaign:
        campaign.emails_unsubscribed += 1
        campaign.calculate_rates()
    
    # Create tracking event
    event = EmailEvent(
        email_send_id=email_send.id,
        event_type=EventType.UNSUBSCRIBED,
        user_agent=request.headers.get("User-Agent"),
        ip_address=request.client.host,
        event_data=f'{{"timestamp": "{datetime.now(timezone.utc).isoformat()}"}}'
    )
    
    db.add(event)
    db.commit()
    
    # Return unsubscribe confirmation page (HTML)
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Unsubscribed - Oyi Lead Generator</title>
        <style>
            body { font-family: Arial, sans-serif; text-align: center; padding: 50px; }
            .container { max-width: 600px; margin: 0 auto; }
            .success { color: #28a745; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1 class="success">✓ Successfully Unsubscribed</h1>
            <p>You have been successfully unsubscribed from our email list.</p>
            <p>You will no longer receive emails from this campaign.</p>
            <p>If you have any questions, please contact our support team.</p>
        </div>
    </body>
    </html>
    """
    
    return Response(content=html_content, media_type="text/html")


@router.get("/campaign/{campaign_id}/sends", response_model=EmailSendList)
async def get_campaign_email_sends(
    campaign_id: int,
    status: Optional[EmailStatus] = Query(None, description="Filter by email status"),
    page: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(50, ge=1, le=100, description="Items per page"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get email sends for a specific campaign"""
    
    # Verify campaign exists
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    
    # TODO: Add organization membership check
    
    # Base query
    query = db.query(EmailSend).filter(EmailSend.campaign_id == campaign_id)
    
    # Apply status filter
    if status:
        query = query.filter(EmailSend.status == status)
    
    # Order by creation date (newest first)
    query = query.order_by(EmailSend.created_at.desc())
    
    # Get total count
    total = query.count()
    
    # Apply pagination
    offset = (page - 1) * per_page
    email_sends = query.offset(offset).limit(per_page).all()
    
    # Calculate pagination info
    pages = (total + per_page - 1) // per_page
    
    return EmailSendList(
        email_sends=email_sends,
        total=total,
        page=page,
        per_page=per_page,
        pages=pages
    )


@router.get("/campaign/{campaign_id}/analytics")
async def get_campaign_analytics(
    campaign_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get detailed analytics for a specific campaign"""
    
    # Verify campaign exists
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    
    # TODO: Add organization membership check
    
    # Get all email sends for this campaign
    email_sends = db.query(EmailSend).filter(EmailSend.campaign_id == campaign_id).all()
    
    # Count by status
    status_counts = {}
    for status in EmailStatus:
        count = sum(1 for es in email_sends if es.status == status)
        if count > 0:
            status_counts[status.value] = count
    
    # Calculate detailed metrics
    total_recipients = campaign.total_recipients or len(email_sends)
    emails_sent = campaign.emails_sent or 0
    emails_delivered = campaign.emails_delivered or 0
    emails_opened = campaign.emails_opened or 0
    emails_clicked = campaign.emails_clicked or 0
    emails_bounced = campaign.emails_bounced or 0
    emails_unsubscribed = campaign.emails_unsubscribed or 0
    
    # Calculate rates
    delivery_rate = (emails_delivered / emails_sent * 100) if emails_sent > 0 else 0
    open_rate = (emails_opened / emails_delivered * 100) if emails_delivered > 0 else 0
    click_rate = (emails_clicked / emails_opened * 100) if emails_opened > 0 else 0
    bounce_rate = (emails_bounced / emails_sent * 100) if emails_sent > 0 else 0
    unsubscribe_rate = (emails_unsubscribed / emails_sent * 100) if emails_sent > 0 else 0
    
    # Get recent opens and clicks
    recent_opens = []
    recent_clicks = []
    for es in email_sends:
        if es.opened_at:
            recent_opens.append({
                "email": es.recipient_email,
                "opened_at": es.opened_at.isoformat()
            })
        if es.first_clicked_at:
            recent_clicks.append({
                "email": es.recipient_email,
                "clicked_at": es.first_clicked_at.isoformat()
            })
    
    # Sort by timestamp (most recent first)
    recent_opens.sort(key=lambda x: x["opened_at"], reverse=True)
    recent_clicks.sort(key=lambda x: x["clicked_at"], reverse=True)
    
    return {
        "campaign_id": campaign_id,
        "campaign_name": campaign.name,
        "campaign_status": campaign.status.value if hasattr(campaign.status, 'value') else campaign.status,
        "total_recipients": total_recipients,
        "emails_sent": emails_sent,
        "emails_delivered": emails_delivered,
        "emails_opened": emails_opened,
        "emails_clicked": emails_clicked,
        "emails_bounced": emails_bounced,
        "emails_unsubscribed": emails_unsubscribed,
        "delivery_rate": round(delivery_rate, 2),
        "open_rate": round(open_rate, 2),
        "click_rate": round(click_rate, 2),
        "bounce_rate": round(bounce_rate, 2),
        "unsubscribe_rate": round(unsubscribe_rate, 2),
        "status_breakdown": status_counts,
        "recent_opens": recent_opens[:10],  # Last 10 opens
        "recent_clicks": recent_clicks[:10],  # Last 10 clicks
        "started_at": campaign.started_at.isoformat() if campaign.started_at else None,
        "completed_at": campaign.completed_at.isoformat() if campaign.completed_at else None,
        "created_at": campaign.created_at.isoformat()
    }


@router.get("/send/{email_send_id}", response_model=EmailSendResponse)
async def get_email_send(
    email_send_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get details of a specific email send"""
    
    email_send = db.query(EmailSend).filter(EmailSend.id == email_send_id).first()
    if not email_send:
        raise HTTPException(status_code=404, detail="Email send record not found")
    
    # TODO: Add organization membership check
    
    return email_send


@router.get("/send/{email_send_id}/events")
async def get_email_send_events(
    email_send_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all tracking events for a specific email send"""
    
    email_send = db.query(EmailSend).filter(EmailSend.id == email_send_id).first()
    if not email_send:
        raise HTTPException(status_code=404, detail="Email send record not found")
    
    # TODO: Add organization membership check
    
    # Get all events for this email send
    events = db.query(EmailEvent).filter(
        EmailEvent.email_send_id == email_send_id
    ).order_by(EmailEvent.created_at.asc()).all()
    
    # Format events for response
    formatted_events = []
    for event in events:
        formatted_events.append({
            "id": event.id,
            "event_type": event.event_type,
            "timestamp": event.created_at,
            "user_agent": event.user_agent,
            "ip_address": event.ip_address,
            "clicked_url": event.clicked_url,
            "event_data": event.event_data
        })
    
    return {
        "email_send_id": email_send_id,
        "tracking_id": email_send.tracking_id,
        "events": formatted_events,
        "total_events": len(formatted_events)
    }


@router.post("/webhook/bounce")
async def handle_email_bounce(
    request: Request,
    db: Session = Depends(get_db)
):
    """Handle email bounce webhooks from email providers"""
    
    # This is a placeholder for email provider webhook handling
    # Different providers (SendGrid, Mailgun, etc.) have different webhook formats
    
    try:
        webhook_data = await request.json()
        
        # Extract tracking information from webhook
        # This would need to be customized based on your email provider
        
        # Example for generic webhook:
        if "tracking_id" in webhook_data:
            tracking_id = webhook_data["tracking_id"]
            bounce_type = webhook_data.get("bounce_type", "hard")
            
            # Find email send record
            email_send = db.query(EmailSend).filter(EmailSend.tracking_id == tracking_id).first()
            
            if email_send:
                # Update email send status
                email_send.status = EmailStatus.BOUNCED
                email_send.bounced_at = datetime.now(timezone.utc)
                email_send.error_message = f"Bounced: {bounce_type}"
                
                # Update campaign statistics
                campaign = db.query(Campaign).filter(Campaign.id == email_send.campaign_id).first()
                if campaign:
                    campaign.emails_bounced += 1
                    campaign.calculate_rates()
                
                # Create tracking event
                event_type = EventType.HARD_BOUNCE if bounce_type == "hard" else EventType.SOFT_BOUNCE
                event = EmailEvent(
                    email_send_id=email_send.id,
                    event_type=event_type,
                    event_data=str(webhook_data)
                )
                
                db.add(event)
                db.commit()
        
        return {"status": "processed"}
        
    except Exception as e:
        # Log error but don't fail the webhook
        print(f"Error processing bounce webhook: {str(e)}")
        return {"status": "error", "message": str(e)}


@router.get("/stats/organization/{organization_id}")
async def get_organization_email_stats(
    organization_id: int,
    days: int = Query(30, ge=1, le=365, description="Number of days to analyze"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get email statistics for an organization"""
    
    # TODO: Add organization membership check
    
    from datetime import timedelta
    from sqlalchemy import func
    
    # Calculate date range
    end_date = datetime.now(timezone.utc)
    start_date = end_date - timedelta(days=days)
    
    # Get campaigns in the date range
    campaigns = db.query(Campaign).filter(
        Campaign.organization_id == organization_id,
        Campaign.created_at >= start_date
    ).all()
    
    # Aggregate statistics
    total_campaigns = len(campaigns)
    total_emails_sent = sum(c.emails_sent for c in campaigns)
    total_emails_delivered = sum(c.emails_delivered for c in campaigns)
    total_emails_opened = sum(c.emails_opened for c in campaigns)
    total_emails_clicked = sum(c.emails_clicked for c in campaigns)
    total_emails_bounced = sum(c.emails_bounced for c in campaigns)
    total_unsubscribed = sum(c.emails_unsubscribed for c in campaigns)
    
    # Calculate rates
    delivery_rate = (total_emails_delivered / total_emails_sent * 100) if total_emails_sent > 0 else 0
    open_rate = (total_emails_opened / total_emails_delivered * 100) if total_emails_delivered > 0 else 0
    click_rate = (total_emails_clicked / total_emails_opened * 100) if total_emails_opened > 0 else 0
    bounce_rate = (total_emails_bounced / total_emails_sent * 100) if total_emails_sent > 0 else 0
    unsubscribe_rate = (total_unsubscribed / total_emails_sent * 100) if total_emails_sent > 0 else 0
    
    return {
        "organization_id": organization_id,
        "period_days": days,
        "start_date": start_date,
        "end_date": end_date,
        "total_campaigns": total_campaigns,
        "total_emails_sent": total_emails_sent,
        "total_emails_delivered": total_emails_delivered,
        "total_emails_opened": total_emails_opened,
        "total_emails_clicked": total_emails_clicked,
        "total_emails_bounced": total_emails_bounced,
        "total_unsubscribed": total_unsubscribed,
        "delivery_rate": round(delivery_rate, 2),
        "open_rate": round(open_rate, 2),
        "click_rate": round(click_rate, 2),
        "bounce_rate": round(bounce_rate, 2),
        "unsubscribe_rate": round(unsubscribe_rate, 2)
    }

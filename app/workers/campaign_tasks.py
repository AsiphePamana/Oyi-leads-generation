from celery import current_task, group
from sqlalchemy.orm import Session
from typing import Dict, Any, List
from datetime import datetime, timezone, timedelta
import json
import logging
import redis
import re
from html import unescape

from app.core.celery_app import celery_app
from app.core.database import get_db
from app.core.config import settings
from app.models.campaign import Campaign, CampaignStatus, CampaignType
from app.models.email_template import EmailTemplate
from app.models.email_send import EmailSend, EmailStatus
from app.models.lead import Lead, LeadStatus
from app.models.user import User
from app.models.organization import Organization
from app.workers.email_tasks import send_campaign_batch

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def strip_html_tags(html_text: str) -> str:
    """
    Convert HTML to plain text for email text version
    
    Args:
        html_text: HTML content string
        
    Returns:
        Plain text version with HTML tags removed
    """
    if not html_text:
        return ""
    
    # Remove HTML tags
    text = re.sub(r'<[^>]+>', '', html_text)
    
    # Unescape HTML entities (&nbsp;, &lt;, etc.)
    text = unescape(text)
    
    # Clean up excessive whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    
    # Replace multiple line breaks with double line break
    text = re.sub(r'\n\s*\n', '\n\n', text)
    
    return text


def send_websocket_notification(user_id: int, notification_data: dict):
    """
    Send real-time notification to user via WebSocket using Redis pub/sub
    
    Args:
        user_id: User ID to send notification to
        notification_data: Notification data dictionary
    """
    try:
        redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True)
        channel = f"notifications:user:{user_id}"
        
        # Add timestamp if not present
        if "timestamp" not in notification_data:
            notification_data["timestamp"] = datetime.utcnow().isoformat()
        
        # Publish to Redis
        redis_client.publish(channel, json.dumps(notification_data))
        redis_client.close()
        
        logger.debug(f"Sent WebSocket notification to user {user_id}: {notification_data.get('type')}")
    except Exception as e:
        logger.error(f"Error sending WebSocket notification: {e}")


@celery_app.task(bind=True, queue='campaigns')
def start_campaign(self, campaign_id: int) -> Dict[str, Any]:
    """
    Start a campaign by creating email send records and queuing batch tasks
    
    Args:
        campaign_id: ID of the campaign to start
        
    Returns:
        Dict with campaign start results
    """
    db = next(get_db())
    
    try:
        logger.info(f"start_campaign task started for campaign_id={campaign_id}")
        
        # Get campaign
        campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
        if not campaign:
            logger.error(f"Campaign {campaign_id} not found in database")
            return {"success": False, "error": "Campaign not found"}
        
        logger.info(f"Campaign {campaign_id}: Current status={campaign.status}")
        
        # Allow both SCHEDULED (from scheduler) and RUNNING (from immediate send)
        if campaign.status not in [CampaignStatus.SCHEDULED, CampaignStatus.RUNNING]:
            logger.warning(f"Campaign {campaign_id}: Status is {campaign.status}, expected SCHEDULED or RUNNING. Skipping start.")
            return {"success": False, "error": f"Campaign status is {campaign.status}, expected SCHEDULED or RUNNING"}
        
        # Get email content (either from template or direct campaign fields)
        if campaign.email_template_id:
            # Using template
            template = db.query(EmailTemplate).filter(EmailTemplate.id == campaign.email_template_id).first()
            if not template:
                return {"success": False, "error": "Email template not found"}
            subject = template.subject
            
            # Check if template has proper html_content
            if template.html_content and template.html_content.strip():
                # Template has HTML content - use it
                html_content = template.html_content
                text_content = template.text_content or strip_html_tags(template.html_content)
                logger.info(f"Campaign {campaign_id}: Using template's html_content")
            elif template.text_content and template.text_content.strip():
                # Template only has text_content - check if it's HTML
                if '<' in template.text_content and '>' in template.text_content:
                    # text_content contains HTML - use as HTML
                    html_content = template.text_content
                    text_content = strip_html_tags(template.text_content)
                    logger.info(f"Campaign {campaign_id}: Template text_content contains HTML, converting")
                else:
                    # Plain text
                    html_content = None
                    text_content = template.text_content
                    logger.info(f"Campaign {campaign_id}: Template has plain text content")
            else:
                # Template has no content - this shouldn't happen but handle it
                logger.warning(f"Campaign {campaign_id}: Template has no content, using campaign body as fallback")
                if campaign.body and ('<' in campaign.body and '>' in campaign.body):
                    html_content = campaign.body
                    text_content = strip_html_tags(campaign.body)
                else:
                    html_content = None
                    text_content = campaign.body or ""
        else:
            # Using direct campaign content
            if not campaign.subject or not campaign.body:
                return {"success": False, "error": "Campaign must have subject and body"}
            subject = campaign.subject
            
            # Detect if body contains HTML tags
            if campaign.body and ('<' in campaign.body and '>' in campaign.body):
                # Body contains HTML - send as HTML with plain text fallback
                html_content = campaign.body
                text_content = strip_html_tags(campaign.body)
                logger.info(f"Campaign {campaign_id}: Detected HTML content, sending both HTML and plain text versions")
            else:
                # Body is plain text only
                html_content = None
                text_content = campaign.body
                logger.info(f"Campaign {campaign_id}: Plain text content detected")
        
        # Get target leads
        logger.info(f"Campaign {campaign_id}: Fetching target leads...")
        target_leads = get_campaign_target_leads(db, campaign)
        if not target_leads:
            logger.warning(f"Campaign {campaign_id}: No target leads found")
            return {"success": False, "error": "No target leads found"}
        
        logger.info(f"Campaign {campaign_id}: Found {len(target_leads)} target leads with valid emails")
        
        # Test SMTP connection before proceeding
        from app.services.email_service import EmailService
        from app.models.user import User
        
        user = db.query(User).filter(User.id == campaign.created_by_id).first()
        if not user:
            logger.error(f"Campaign {campaign_id}: User {campaign.created_by_id} not found")
            return {"success": False, "error": "Campaign creator not found"}
        
        try:
            email_service = EmailService(user=user)
            connection_test = email_service.test_connection()
            
            if not connection_test.get("success"):
                error_msg = connection_test.get("error", "SMTP connection failed")
                logger.error(f"Campaign {campaign_id}: SMTP test failed - {error_msg}")
                
                # Mark campaign as failed
                campaign.status = CampaignStatus.FAILED
                db.commit()
                
                return {"success": False, "error": f"SMTP connection failed: {error_msg}"}
            
            logger.info(f"Campaign {campaign_id}: SMTP connection test passed")
            
        except ValueError as e:
            # EmailService raises ValueError if SMTP not configured
            logger.error(f"Campaign {campaign_id}: SMTP not configured - {str(e)}")
            campaign.status = CampaignStatus.FAILED
            db.commit()
            return {"success": False, "error": str(e)}
        
        # Update campaign status (only if not already RUNNING)
        if campaign.status != CampaignStatus.RUNNING:
            campaign.status = CampaignStatus.RUNNING
            campaign.started_at = datetime.now(timezone.utc)
        campaign.total_recipients = len(target_leads)
        
        logger.info(f"Campaign {campaign_id}: Status={campaign.status}, total_recipients={len(target_leads)}")
        
        # Get attachments from template if available
        attachments = None
        if campaign.email_template_id and template and template.attachments:
            attachments = template.attachments
            logger.info(f"Campaign {campaign_id}: Template has {len(attachments)} attachment(s)")
        
        # Create email send records
        email_sends = []
        for lead in target_leads:
            email_send = EmailSend(
                campaign_id=campaign.id,
                lead_id=lead.id,
                recipient_email=lead.email,
                recipient_name=lead.full_name,
                subject=subject,
                html_content=html_content,
                text_content=text_content,
                attachments=attachments,  # Copy attachments from template
                status=EmailStatus.PENDING
            )
            db.add(email_send)
            email_sends.append(email_send)
        
        db.commit()
        logger.info(f"Campaign {campaign_id}: Created {len(email_sends)} email send records")
        
        # Get email send IDs after commit
        email_send_ids = [es.id for es in email_sends]
        
        # Create batches for sending
        batch_size = campaign.batch_size
        batches = [email_send_ids[i:i + batch_size] for i in range(0, len(email_send_ids), batch_size)]
        logger.info(f"Campaign {campaign_id}: Split into {len(batches)} batches of size {batch_size}")
        
        # Queue batch tasks with delays
        batch_delay = campaign.batch_delay_minutes * 60  # Convert to seconds
        logger.info(f"Campaign {campaign_id}: Batch delay set to {batch_delay} seconds")
        
        for i, batch_ids in enumerate(batches):
            # Schedule each batch with increasing delay
            eta = datetime.now(timezone.utc) + timedelta(seconds=i * batch_delay)
            send_campaign_batch.apply_async(
                args=[campaign.id, batch_ids],
                eta=eta
            )
        
        logger.info(f"Campaign {campaign_id} started with {len(target_leads)} recipients in {len(batches)} batches")
        
        # Send real-time notification to user
        send_websocket_notification(
            user_id=campaign.created_by_id,
            notification_data={
                "type": "campaign_started",
                "campaign_id": campaign.id,
                "campaign_name": campaign.name,
                "total_recipients": len(target_leads),
                "total_batches": len(batches),
                "message": f"Campaign '{campaign.name}' has started sending to {len(target_leads)} recipients"
            }
        )
        
        return {
            "success": True,
            "campaign_id": campaign_id,
            "total_recipients": len(target_leads),
            "total_batches": len(batches),
            "batch_size": batch_size
        }
        
    except Exception as e:
        db.rollback()
        logger.error(f"Error starting campaign {campaign_id}: {str(e)}")
        return {"success": False, "error": str(e)}
    
    finally:
        db.close()


@celery_app.task
def pause_campaign(campaign_id: int) -> Dict[str, Any]:
    """
    Pause a running campaign
    
    Args:
        campaign_id: ID of the campaign to pause
        
    Returns:
        Dict with pause results
    """
    db = next(get_db())
    
    try:
        campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
        if not campaign:
            return {"success": False, "error": "Campaign not found"}
        
        if campaign.status != CampaignStatus.RUNNING:
            return {"success": False, "error": f"Campaign status is {campaign.status}, expected RUNNING"}
        
        # Update campaign status
        campaign.status = CampaignStatus.PAUSED
        db.commit()
        
        # TODO: Cancel pending Celery tasks for this campaign
        # This would require storing task IDs and using celery_app.control.revoke()
        
        logger.info(f"Campaign {campaign_id} paused")
        
        # Send pause notification to user
        send_websocket_notification(
            user_id=campaign.created_by_id,
            notification_data={
                "type": "campaign_paused",
                "campaign_id": campaign.id,
                "campaign_name": campaign.name,
                "emails_sent": campaign.emails_sent,
                "total_recipients": campaign.total_recipients,
                "message": f"Campaign '{campaign.name}' has been paused"
            }
        )
        
        return {"success": True, "campaign_id": campaign_id}
        
    except Exception as e:
        db.rollback()
        logger.error(f"Error pausing campaign {campaign_id}: {str(e)}")
        return {"success": False, "error": str(e)}
    
    finally:
        db.close()


@celery_app.task
def resume_campaign(campaign_id: int) -> Dict[str, Any]:
    """
    Resume a paused campaign
    
    Args:
        campaign_id: ID of the campaign to resume
        
    Returns:
        Dict with resume results
    """
    db = next(get_db())
    
    try:
        campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
        if not campaign:
            return {"success": False, "error": "Campaign not found"}
        
        if campaign.status != CampaignStatus.PAUSED:
            return {"success": False, "error": f"Campaign status is {campaign.status}, expected PAUSED"}
        
        # Get pending email sends
        pending_sends = db.query(EmailSend).filter(
            EmailSend.campaign_id == campaign_id,
            EmailSend.status == EmailStatus.PENDING
        ).all()
        
        if not pending_sends:
            # No pending sends, mark campaign as completed
            campaign.status = CampaignStatus.COMPLETED
            campaign.completed_at = datetime.now(timezone.utc)
            db.commit()
            return {"success": True, "campaign_id": campaign_id, "message": "Campaign completed - no pending emails"}
        
        # Resume campaign
        campaign.status = CampaignStatus.RUNNING
        db.commit()
        
        # Re-queue pending email sends in batches
        pending_ids = [es.id for es in pending_sends]
        batch_size = campaign.batch_size
        batches = [pending_ids[i:i + batch_size] for i in range(0, len(pending_ids), batch_size)]
        
        batch_delay = campaign.batch_delay_minutes * 60
        
        for i, batch_ids in enumerate(batches):
            eta = datetime.now(timezone.utc) + timedelta(seconds=i * batch_delay)
            send_campaign_batch.apply_async(
                args=[campaign.id, batch_ids],
                eta=eta
            )
        
        logger.info(f"Campaign {campaign_id} resumed with {len(pending_sends)} pending emails")
        
        # Send resume notification to user
        send_websocket_notification(
            user_id=campaign.created_by_id,
            notification_data={
                "type": "campaign_resumed",
                "campaign_id": campaign.id,
                "campaign_name": campaign.name,
                "pending_emails": len(pending_sends),
                "batches_queued": len(batches),
                "message": f"Campaign '{campaign.name}' has been resumed with {len(pending_sends)} remaining emails"
            }
        )
        
        return {
            "success": True,
            "campaign_id": campaign_id,
            "pending_emails": len(pending_sends),
            "batches_queued": len(batches)
        }
        
    except Exception as e:
        db.rollback()
        logger.error(f"Error resuming campaign {campaign_id}: {str(e)}")
        return {"success": False, "error": str(e)}
    
    finally:
        db.close()


@celery_app.task
def cancel_campaign(campaign_id: int) -> Dict[str, Any]:
    """
    Cancel a campaign
    
    Args:
        campaign_id: ID of the campaign to cancel
        
    Returns:
        Dict with cancel results
    """
    db = next(get_db())
    
    try:
        campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
        if not campaign:
            return {"success": False, "error": "Campaign not found"}
        
        if campaign.status in [CampaignStatus.COMPLETED, CampaignStatus.CANCELLED]:
            return {"success": False, "error": f"Campaign is already {campaign.status}"}
        
        # Update campaign status
        campaign.status = CampaignStatus.CANCELLED
        campaign.completed_at = datetime.now(timezone.utc)
        
        # Update pending email sends to failed
        pending_count = db.query(EmailSend).filter(
            EmailSend.campaign_id == campaign_id,
            EmailSend.status == EmailStatus.PENDING
        ).update({
            "status": EmailStatus.FAILED,
            "error_message": "Campaign cancelled"
        })
        
        db.commit()
        
        logger.info(f"Campaign {campaign_id} cancelled, {pending_count} pending emails marked as failed")
        
        return {
            "success": True,
            "campaign_id": campaign_id,
            "cancelled_emails": pending_count
        }
        
    except Exception as e:
        db.rollback()
        logger.error(f"Error cancelling campaign {campaign_id}: {str(e)}")
        return {"success": False, "error": str(e)}
    
    finally:
        db.close()


@celery_app.task
def check_campaign_completion() -> Dict[str, Any]:
    """
    Check for campaigns that should be marked as completed
    This task should be run periodically
    """
    db = next(get_db())
    
    try:
        # Find running campaigns
        running_campaigns = db.query(Campaign).filter(
            Campaign.status == CampaignStatus.RUNNING
        ).all()
        
        completed_count = 0
        
        for campaign in running_campaigns:
            # Check if all emails are sent or failed
            pending_count = db.query(EmailSend).filter(
                EmailSend.campaign_id == campaign.id,
                EmailSend.status.in_([EmailStatus.PENDING, EmailStatus.QUEUED, EmailStatus.SENDING])
            ).count()
            
            if pending_count == 0:
                # Mark campaign as completed
                campaign.status = CampaignStatus.COMPLETED
                campaign.completed_at = datetime.now(timezone.utc)
                campaign.calculate_rates()
                completed_count += 1
                
                # Send completion notification to user
                send_websocket_notification(
                    user_id=campaign.created_by_id,
                    notification_data={
                        "type": "campaign_completed",
                        "campaign_id": campaign.id,
                        "campaign_name": campaign.name,
                        "total_sent": campaign.emails_sent,
                        "total_opened": campaign.emails_opened,
                        "total_clicked": campaign.emails_clicked,
                        "open_rate": round(campaign.open_rate, 2),
                        "click_rate": round(campaign.click_rate, 2),
                        "message": f"Campaign '{campaign.name}' has completed! {campaign.emails_sent} emails sent."
                    }
                )
        
        db.commit()
        
        logger.info(f"Marked {completed_count} campaigns as completed")
        
        return {"success": True, "completed_campaigns": completed_count}
        
    except Exception as e:
        db.rollback()
        logger.error(f"Error checking campaign completion: {str(e)}")
        return {"success": False, "error": str(e)}
    
    finally:
        db.close()


def get_campaign_target_leads(db: Session, campaign: Campaign) -> List[Lead]:
    """
    Get target leads for a campaign based on filters or explicit lead IDs
    
    Args:
        db: Database session
        campaign: Campaign object
        
    Returns:
        List of Lead objects
    """
    try:
        # Start with base query
        query = db.query(Lead).filter(
            Lead.organization_id == campaign.organization_id,
            Lead.is_active == True
        )
        
        # If specific lead IDs are provided
        if campaign.target_lead_ids:
            try:
                lead_ids = json.loads(campaign.target_lead_ids)
                if lead_ids:
                    query = query.filter(Lead.id.in_(lead_ids))
            except json.JSONDecodeError:
                logger.warning(f"Invalid JSON in target_lead_ids for campaign {campaign.id}")
        
        # Apply lead filters if provided
        if campaign.lead_filters:
            try:
                filters = json.loads(campaign.lead_filters)
                
                # Status filter
                if filters.get("status"):
                    query = query.filter(Lead.status.in_(filters["status"]))
                
                # Priority filter
                if filters.get("priority"):
                    query = query.filter(Lead.priority.in_(filters["priority"]))
                
                # Source filter
                if filters.get("source_ids"):
                    query = query.filter(Lead.source_id.in_(filters["source_ids"]))
                
                # Score range filter
                if filters.get("min_score") is not None:
                    query = query.filter(Lead.lead_score >= filters["min_score"])
                if filters.get("max_score") is not None:
                    query = query.filter(Lead.lead_score <= filters["max_score"])
                
                # Date range filter
                if filters.get("created_after"):
                    created_after = datetime.fromisoformat(filters["created_after"])
                    query = query.filter(Lead.created_at >= created_after)
                if filters.get("created_before"):
                    created_before = datetime.fromisoformat(filters["created_before"])
                    query = query.filter(Lead.created_at <= created_before)
                
            except (json.JSONDecodeError, ValueError) as e:
                logger.warning(f"Invalid lead filters for campaign {campaign.id}: {str(e)}")
        
        # Ensure leads have valid email addresses
        query = query.filter(Lead.email.isnot(None), Lead.email != "")
        
        logger.info(f"Campaign {campaign.id}: Filtered leads with valid emails")
        
        return query.all()
        
    except Exception as e:
        logger.error(f"Error getting target leads for campaign {campaign.id}: {str(e)}")
        return []


@celery_app.task
def schedule_campaigns() -> Dict[str, Any]:
    """
    Check for campaigns that should be started based on their scheduled time
    This task should be run every minute
    """
    db = next(get_db())
    
    try:
        # Find scheduled campaigns that should start now
        now = datetime.now(timezone.utc)
        
        scheduled_campaigns = db.query(Campaign).filter(
            Campaign.status == CampaignStatus.SCHEDULED,
            Campaign.scheduled_at <= now
        ).all()
        
        started_count = 0
        
        for campaign in scheduled_campaigns:
            try:
                # Start the campaign
                result = start_campaign.delay(campaign.id)
                started_count += 1
                logger.info(f"Started scheduled campaign {campaign.id}")
                
            except Exception as e:
                logger.error(f"Error starting scheduled campaign {campaign.id}: {str(e)}")
        
        return {"success": True, "started_campaigns": started_count}
        
    except Exception as e:
        logger.error(f"Error in schedule_campaigns task: {str(e)}")
        return {"success": False, "error": str(e)}
    
    finally:
        db.close()


@celery_app.task
def process_scheduled_campaigns() -> Dict[str, Any]:
    """
    Process campaigns that are scheduled to start
    Runs every 5 minutes
    """
    return schedule_campaigns()


@celery_app.task
def update_campaign_statistics() -> Dict[str, Any]:
    """
    Update campaign statistics (open rate, click rate, etc.)
    Runs every hour
    """
    db = next(get_db())
    
    try:
        # Get all active campaigns
        campaigns = db.query(Campaign).filter(
            Campaign.status.in_([CampaignStatus.RUNNING, CampaignStatus.COMPLETED])
        ).all()
        
        updated_count = 0
        
        for campaign in campaigns:
            try:
                # Get email send statistics
                # Count all emails that have been sent (not just status=SENT, but also DELIVERED, OPENED, CLICKED)
                total_sent = db.query(EmailSend).filter(
                    EmailSend.campaign_id == campaign.id,
                    EmailSend.status.in_([
                        EmailStatus.SENT,
                        EmailStatus.DELIVERED,
                        EmailStatus.OPENED,
                        EmailStatus.CLICKED
                    ])
                ).count()
                
                total_opened = db.query(EmailSend).filter(
                    EmailSend.campaign_id == campaign.id,
                    EmailSend.opened_at.isnot(None)
                ).count()
                
                total_clicked = db.query(EmailSend).filter(
                    EmailSend.campaign_id == campaign.id,
                    EmailSend.first_clicked_at.isnot(None)
                ).count()
                
                total_bounced = db.query(EmailSend).filter(
                    EmailSend.campaign_id == campaign.id,
                    EmailSend.status == EmailStatus.BOUNCED
                ).count()
                
                total_failed = db.query(EmailSend).filter(
                    EmailSend.campaign_id == campaign.id,
                    EmailSend.status == EmailStatus.FAILED
                ).count()
                
                # Update campaign statistics
                campaign.emails_sent = total_sent
                campaign.emails_opened = total_opened
                campaign.emails_clicked = total_clicked
                campaign.emails_bounced = total_bounced
                campaign.emails_failed = total_failed
                
                # Calculate rates
                if total_sent > 0:
                    campaign.open_rate = (total_opened / total_sent) * 100
                    campaign.click_rate = (total_clicked / total_sent) * 100
                    campaign.bounce_rate = (total_bounced / total_sent) * 100
                
                updated_count += 1
                
            except Exception as e:
                logger.error(f"Error updating statistics for campaign {campaign.id}: {e}")
                continue
        
        db.commit()
        
        logger.info(f"Updated statistics for {updated_count} campaigns")
        
        return {
            "success": True,
            "updated_campaigns": updated_count
        }
        
    except Exception as e:
        logger.error(f"Error in update_campaign_statistics: {e}")
        return {"success": False, "error": str(e)}
    
    finally:
        db.close()

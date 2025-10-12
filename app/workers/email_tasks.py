from celery import current_task
from sqlalchemy.orm import Session
from typing import Dict, Any, List
from datetime import datetime, timezone
import asyncio
import logging

from app.core.celery_app import celery_app
from app.core.database import get_db
from app.services.email_service import email_service
from app.models.email_send import EmailSend, EmailStatus
from app.models.email_event import EmailEvent, EventType
from app.models.campaign import Campaign, CampaignStatus
from app.models.email_template import EmailTemplate
from app.models.lead import Lead
from app.models.user import User
from app.models.organization import Organization

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@celery_app.task(bind=True, max_retries=3, default_retry_delay=60)
def send_single_email(self, email_send_id: int) -> Dict[str, Any]:
    """
    Send a single email task
    
    Args:
        email_send_id: ID of the EmailSend record to process
        
    Returns:
        Dict with success status and details
    """
    db = next(get_db())
    
    try:
        # Get email send record
        email_send = db.query(EmailSend).filter(EmailSend.id == email_send_id).first()
        if not email_send:
            return {"success": False, "error": "EmailSend record not found"}
        
        # Update status to sending
        email_send.status = EmailStatus.SENDING
        email_send.queued_at = datetime.now(timezone.utc)
        db.commit()
        
        # Create queued event
        queued_event = EmailEvent(
            email_send_id=email_send.id,
            event_type=EventType.QUEUED,
            event_data='{"task_id": "' + str(self.request.id) + '"}'
        )
        db.add(queued_event)
        db.commit()
        
        # Get related data for template rendering
        campaign = db.query(Campaign).filter(Campaign.id == email_send.campaign_id).first()
        lead = db.query(Lead).filter(Lead.id == email_send.lead_id).first()
        user = db.query(User).filter(User.id == campaign.created_by_id).first()
        organization = db.query(Organization).filter(Organization.id == campaign.organization_id).first()
        template = db.query(EmailTemplate).filter(EmailTemplate.id == campaign.email_template_id).first()
        
        if not all([campaign, lead, user, organization, template]):
            raise Exception("Missing required data for email sending")
        
        # Prepare template variables
        variables = email_service.prepare_email_variables(lead, user, organization, email_send)
        
        # Render email content
        rendered_subject = email_service.render_template_content(email_send.subject, variables)
        rendered_html = email_service.render_template_content(email_send.html_content or "", variables) if email_send.html_content else None
        rendered_text = email_service.render_template_content(email_send.text_content or "", variables) if email_send.text_content else None
        
        # Send email synchronously (Celery tasks should be sync)
        result = email_service.send_email_sync(
            to_email=email_send.recipient_email,
            to_name=email_send.recipient_name or lead.full_name,
            subject=rendered_subject,
            html_content=rendered_html,
            text_content=rendered_text,
            tracking_id=email_send.tracking_id
        )
        
        if result["success"]:
            # Update email send status
            email_send.status = EmailStatus.SENT
            email_send.sent_at = datetime.now(timezone.utc)
            email_send.provider_message_id = result.get("message_id")
            email_send.provider_response = str(result)
            
            # Create sent event
            sent_event = EmailEvent(
                email_send_id=email_send.id,
                event_type=EventType.SENT,
                event_data=f'{{"message_id": "{result.get("message_id", "")}", "timestamp": "{result["timestamp"]}"}}'
            )
            db.add(sent_event)
            
            # Update campaign statistics
            campaign.emails_sent += 1
            
            logger.info(f"Email sent successfully: {email_send_id}")
            
        else:
            # Update email send with error
            email_send.status = EmailStatus.FAILED
            email_send.error_message = result["error"]
            email_send.retry_count += 1
            
            # Create failed event
            failed_event = EmailEvent(
                email_send_id=email_send.id,
                event_type=EventType.FAILED,
                event_data=f'{{"error": "{result["error"]}", "retry_count": {email_send.retry_count}}}'
            )
            db.add(failed_event)
            
            logger.error(f"Email send failed: {email_send_id}, Error: {result['error']}")
            
            # Retry if under max retries
            if email_send.retry_count < email_send.max_retries:
                db.commit()
                raise self.retry(countdown=60 * email_send.retry_count)  # Exponential backoff
        
        db.commit()
        return result
        
    except Exception as e:
        db.rollback()
        logger.error(f"Error in send_single_email task: {str(e)}")
        
        # Update email send with error if it exists
        if 'email_send' in locals():
            email_send.status = EmailStatus.FAILED
            email_send.error_message = str(e)
            email_send.retry_count += 1
            db.commit()
        
        # Retry if under max retries
        if hasattr(self, 'request') and self.request.retries < self.max_retries:
            raise self.retry(countdown=60 * (self.request.retries + 1))
        
        return {"success": False, "error": str(e)}
    
    finally:
        db.close()


@celery_app.task(bind=True)
def send_campaign_batch(self, campaign_id: int, email_send_ids: List[int]) -> Dict[str, Any]:
    """
    Send a batch of emails for a campaign
    
    Args:
        campaign_id: ID of the campaign
        email_send_ids: List of EmailSend IDs to process
        
    Returns:
        Dict with batch processing results
    """
    db = next(get_db())
    
    try:
        campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
        if not campaign:
            return {"success": False, "error": "Campaign not found"}
        
        results = {
            "campaign_id": campaign_id,
            "batch_size": len(email_send_ids),
            "successful": 0,
            "failed": 0,
            "errors": []
        }
        
        # Process each email in the batch
        for email_send_id in email_send_ids:
            try:
                # Queue individual email task
                task_result = send_single_email.delay(email_send_id)
                
                # Wait for result (with timeout)
                result = task_result.get(timeout=30)
                
                if result.get("success"):
                    results["successful"] += 1
                else:
                    results["failed"] += 1
                    results["errors"].append({
                        "email_send_id": email_send_id,
                        "error": result.get("error", "Unknown error")
                    })
                    
            except Exception as e:
                results["failed"] += 1
                results["errors"].append({
                    "email_send_id": email_send_id,
                    "error": str(e)
                })
                logger.error(f"Error processing email {email_send_id}: {str(e)}")
        
        # Update campaign statistics
        campaign.emails_delivered += results["successful"]  # Assume delivered for now
        campaign.calculate_rates()
        db.commit()
        
        logger.info(f"Batch completed for campaign {campaign_id}: {results['successful']} successful, {results['failed']} failed")
        
        return results
        
    except Exception as e:
        db.rollback()
        logger.error(f"Error in send_campaign_batch task: {str(e)}")
        return {"success": False, "error": str(e)}
    
    finally:
        db.close()


@celery_app.task
def process_email_bounces() -> Dict[str, Any]:
    """
    Process email bounces and update email send statuses
    This would typically integrate with email provider webhooks
    """
    db = next(get_db())
    
    try:
        # This is a placeholder for bounce processing
        # In a real implementation, this would:
        # 1. Check email provider API for bounces
        # 2. Update EmailSend records with bounce status
        # 3. Create EmailEvent records for bounces
        # 4. Update campaign statistics
        
        logger.info("Email bounce processing completed")
        return {"success": True, "message": "Bounce processing completed"}
        
    except Exception as e:
        logger.error(f"Error in process_email_bounces task: {str(e)}")
        return {"success": False, "error": str(e)}
    
    finally:
        db.close()


@celery_app.task
def cleanup_old_email_events() -> Dict[str, Any]:
    """
    Clean up old email events to prevent database bloat
    """
    db = next(get_db())
    
    try:
        # Delete email events older than 90 days
        from datetime import timedelta
        cutoff_date = datetime.now(timezone.utc) - timedelta(days=90)
        
        deleted_count = db.query(EmailEvent).filter(
            EmailEvent.created_at < cutoff_date
        ).delete()
        
        db.commit()
        
        logger.info(f"Cleaned up {deleted_count} old email events")
        return {"success": True, "deleted_count": deleted_count}
        
    except Exception as e:
        db.rollback()
        logger.error(f"Error in cleanup_old_email_events task: {str(e)}")
        return {"success": False, "error": str(e)}
    
    finally:
        db.close()


@celery_app.task
def test_email_configuration() -> Dict[str, Any]:
    """
    Test email configuration and connectivity
    """
    try:
        result = email_service.test_email_connection()
        logger.info(f"Email configuration test: {result}")
        return result
        
    except Exception as e:
        logger.error(f"Error testing email configuration: {str(e)}")
        return {"success": False, "error": str(e)}

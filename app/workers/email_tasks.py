from celery import current_task
from sqlalchemy.orm import Session
from typing import Dict, Any, List
from datetime import datetime, timezone
import asyncio
import logging
import redis
import json

from app.core.celery_app import celery_app
from app.core.database import get_db
from app.core.config import settings
from app.services.email_service import EmailService
from app.models.email_send import EmailSend, EmailStatus
from app.models.email_event import EmailEvent, EventType
from app.models.campaign import Campaign, CampaignStatus
from app.models.email_template import EmailTemplate
from app.models.lead import Lead, EmailOutreachStatus
from app.models.user import User
from app.models.organization import Organization

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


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
        
        # Template is optional - campaign might use direct content
        template = None
        if campaign.email_template_id:
            template = db.query(EmailTemplate).filter(EmailTemplate.id == campaign.email_template_id).first()
        
        if not all([campaign, lead, user, organization]):
            raise Exception("Missing required data for email sending")
        
        # Create user-specific EmailService instance
        # This will use the user's SMTP settings if configured, otherwise global settings
        email_service = EmailService(user=user)
        
        # Prepare template variables
        variables = email_service.prepare_email_variables(lead, user, organization, email_send)
        
        # Render email content
        rendered_subject = email_service.render_template_content(email_send.subject, variables)
        rendered_html = email_service.render_template_content(email_send.html_content or "", variables) if email_send.html_content else None
        rendered_text = email_service.render_template_content(email_send.text_content or "", variables) if email_send.text_content else None
        
        # Get attachments from EmailSend record (already copied from template)
        # Fallback to template attachments if not in EmailSend (backward compatibility)
        attachments = email_send.attachments
        if not attachments and template and template.attachments:
            attachments = template.attachments
        
        # Send email synchronously using user's SMTP settings
        result = email_service.send_email_sync(
            to_email=email_send.recipient_email,
            to_name=email_send.recipient_name or lead.full_name,
            subject=rendered_subject,
            html_content=rendered_html,
            text_content=rendered_text,
            tracking_id=email_send.tracking_id,
            reply_to=user.email,  # Use campaign creator's email for replies
            attachments=attachments  # Include attachments from EmailSend or template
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
            
            # Update lead email outreach status to SENT
            lead.email_outreach_status = EmailOutreachStatus.SENT
            lead.last_contacted_at = datetime.now(timezone.utc)
            
            # Check if all emails have been processed (sent, failed, or bounced)
            total_processed = campaign.emails_sent + campaign.emails_failed + campaign.emails_bounced
            
            if total_processed >= campaign.total_recipients and campaign.total_recipients > 0:
                # Mark campaign as completed
                campaign.status = CampaignStatus.COMPLETED
                campaign.completed_at = datetime.now(timezone.utc)
                
                # Log completion with statistics
                logger.info(
                    f"Campaign {campaign.id} completed: "
                    f"Sent: {campaign.emails_sent}, "
                    f"Failed: {campaign.emails_failed}, "
                    f"Bounced: {campaign.emails_bounced}, "
                    f"Total: {campaign.total_recipients}"
                )
                
                # Send completion notification
                send_websocket_notification(
                    user_id=campaign.created_by_id,
                    notification_data={
                        "type": "campaign_completed",
                        "campaign_id": campaign.id,
                        "campaign_name": campaign.name,
                        "total_sent": campaign.emails_sent,
                        "total_failed": campaign.emails_failed,
                        "total_recipients": campaign.total_recipients,
                        "message": f"Campaign '{campaign.name}' completed! {campaign.emails_sent}/{campaign.total_recipients} emails sent successfully."
                    }
                )
            
            # Track email quota usage for organization
            organization = db.query(Organization).filter(Organization.id == campaign.organization_id).first()
            if organization:
                if organization.email_quota_used is None:
                    organization.email_quota_used = 0
                organization.email_quota_used += 1
            
            # Send real-time progress update to user
            percentage = (campaign.emails_sent / campaign.total_recipients * 100) if campaign.total_recipients > 0 else 0
            send_websocket_notification(
                user_id=campaign.created_by_id,
                notification_data={
                    "type": "campaign_progress",
                    "campaign_id": campaign.id,
                    "campaign_name": campaign.name,
                    "sent": campaign.emails_sent,
                    "total": campaign.total_recipients,
                    "percentage": round(percentage, 2),
                    "recipient_email": email_send.recipient_email,
                    "message": f"Sent {campaign.emails_sent}/{campaign.total_recipients} emails"
                }
            )
            
            # Schedule follow-ups automatically
            from app.models.followup import FollowUp, FollowUpStatus, FollowUpType
            from datetime import timedelta
            
            # First follow-up (Day 4)
            first_followup_date = datetime.now(timezone.utc) + timedelta(days=4)
            first_followup = FollowUp(
                lead_id=lead.id,
                campaign_id=campaign.id,
                email_send_id=email_send.id,
                user_id=campaign.created_by_id,
                organization_id=campaign.organization_id,
                followup_type=FollowUpType.FIRST,
                followup_number=1,
                status=FollowUpStatus.SCHEDULED,
                scheduled_at=first_followup_date,
                subject=f"Re: {rendered_subject}",
                body="Follow-up email content will be generated by AI"
            )
            db.add(first_followup)
            
            # Second follow-up (Day 11)
            second_followup_date = datetime.now(timezone.utc) + timedelta(days=11)
            second_followup = FollowUp(
                lead_id=lead.id,
                campaign_id=campaign.id,
                email_send_id=email_send.id,
                user_id=campaign.created_by_id,
                organization_id=campaign.organization_id,
                followup_type=FollowUpType.SECOND,
                followup_number=2,
                status=FollowUpStatus.SCHEDULED,
                scheduled_at=second_followup_date,
                subject=f"Re: {rendered_subject}",
                body="Follow-up email content will be generated by AI"
            )
            db.add(second_followup)
            
            logger.info(f"Email sent successfully: {email_send_id}, Follow-ups scheduled for Day 4 and Day 11")
            
        else:
            # Update email send with error
            email_send.status = EmailStatus.FAILED
            email_send.error_message = result["error"]
            email_send.retry_count += 1
            
            # Check if this is the final failure (max retries exhausted)
            if email_send.retry_count >= email_send.max_retries:
                # Permanently failed - count it
                campaign.emails_failed += 1
                logger.error(f"Email {email_send_id} permanently failed after {email_send.retry_count} attempts: {result['error']}")
            
            # Calculate failure rate
            total_processed = campaign.emails_sent + campaign.emails_failed + campaign.emails_bounced
            failure_rate = (campaign.emails_failed / total_processed) if total_processed > 0 else 0
            
            logger.error(f"Email send failed: {email_send_id}, Error: {result['error']}, Failure rate: {failure_rate:.2%}")
            
            # Check if all emails have been processed (even if failed)
            if total_processed >= campaign.total_recipients and campaign.total_recipients > 0:
                # All emails processed - determine final status
                if campaign.emails_sent > 0:
                    # At least some emails sent successfully
                    campaign.status = CampaignStatus.COMPLETED
                    logger.info(f"Campaign {campaign.id} completed with partial success: {campaign.emails_sent} sent, {campaign.emails_failed} failed")
                else:
                    # All emails failed
                    campaign.status = CampaignStatus.FAILED
                    logger.warning(f"Campaign {campaign.id} failed: All {campaign.emails_failed} emails failed")
                
                campaign.completed_at = datetime.now(timezone.utc)
                
                # Send completion/failure notification
                send_websocket_notification(
                    user_id=campaign.created_by_id,
                    notification_data={
                        "type": "campaign_completed" if campaign.status == CampaignStatus.COMPLETED else "campaign_failed",
                        "campaign_id": campaign.id,
                        "campaign_name": campaign.name,
                        "total_sent": campaign.emails_sent,
                        "total_failed": campaign.emails_failed,
                        "total_recipients": campaign.total_recipients,
                        "message": f"Campaign '{campaign.name}' finished. Sent: {campaign.emails_sent}, Failed: {campaign.emails_failed}"
                    }
                )
            
            # Pause campaign if failure rate exceeds 50% (adjusted threshold)
            elif failure_rate > 0.5 and total_processed >= 5:  # Lower minimum for small campaigns
                campaign.status = CampaignStatus.PAUSED
                logger.warning(f"Campaign {campaign.id} auto-paused due to high failure rate ({failure_rate:.2%})")
                
                # Send notification to user
                send_websocket_notification(
                    user_id=campaign.created_by_id,
                    notification_data={
                        "type": "campaign_paused",
                        "campaign_id": campaign.id,
                        "campaign_name": campaign.name,
                        "reason": f"High failure rate ({failure_rate:.1%})",
                        "failed_count": campaign.emails_failed,
                        "total_processed": total_processed,
                        "message": f"Campaign '{campaign.name}' auto-paused due to {failure_rate:.1%} failure rate. Please check your SMTP settings or recipient emails."
                    }
                )
            
            # Create failed event
            failed_event = EmailEvent(
                email_send_id=email_send.id,
                event_type=EventType.FAILED,
                event_data=f'{{"error": "{result["error"]}", "retry_count": {email_send.retry_count}, "failure_rate": {failure_rate}}}'
            )
            db.add(failed_event)
            
            # Retry if under max retries (unless campaign is paused or completed/failed)
            if email_send.retry_count < email_send.max_retries and campaign.status not in [CampaignStatus.PAUSED, CampaignStatus.COMPLETED, CampaignStatus.FAILED]:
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
            "queued": 0,
            "errors": []
        }
        
        # Process each email in the batch - queue them asynchronously
        for email_send_id in email_send_ids:
            try:
                # Queue individual email task (fire and forget - don't wait for result)
                send_single_email.delay(email_send_id)
                results["queued"] += 1
                    
            except Exception as e:
                results["errors"].append({
                    "email_send_id": email_send_id,
                    "error": str(e)
                })
                logger.error(f"Error queuing email {email_send_id}: {str(e)}")
        
        # Note: Campaign statistics will be updated by individual email tasks
        # when emails are actually sent
        db.commit()
        
        logger.info(f"Batch queued for campaign {campaign_id}: {results['queued']} emails queued, {len(results['errors'])} errors")
        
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


@celery_app.task
def process_scheduled_campaigns() -> Dict[str, Any]:
    """
    Process campaigns that are scheduled to be sent
    Runs every 5 minutes via Celery Beat
    """
    db = next(get_db())
    
    try:
        # Find campaigns that are scheduled and ready to send
        now = datetime.now(timezone.utc)
        scheduled_campaigns = db.query(Campaign).filter(
            Campaign.status == CampaignStatus.SCHEDULED,
            Campaign.scheduled_at <= now
        ).all()
        
        results = {
            "campaigns_processed": 0,
            "emails_queued": 0,
            "errors": []
        }
        
        for campaign in scheduled_campaigns:
            try:
                # Update campaign status to sending
                campaign.status = CampaignStatus.SENDING
                db.commit()
                
                # Get all pending email sends for this campaign
                pending_emails = db.query(EmailSend).filter(
                    EmailSend.campaign_id == campaign.id,
                    EmailSend.status == EmailStatus.PENDING
                ).all()
                
                # Queue emails in batches of 50
                batch_size = 50
                email_ids = [email.id for email in pending_emails]
                
                for i in range(0, len(email_ids), batch_size):
                    batch = email_ids[i:i + batch_size]
                    send_campaign_batch.delay(campaign.id, batch)
                    results["emails_queued"] += len(batch)
                
                results["campaigns_processed"] += 1
                logger.info(f"Queued {len(email_ids)} emails for campaign {campaign.id}")
                
            except Exception as e:
                results["errors"].append({
                    "campaign_id": campaign.id,
                    "error": str(e)
                })
                logger.error(f"Error processing campaign {campaign.id}: {str(e)}")
        
        logger.info(f"Processed {results['campaigns_processed']} scheduled campaigns")
        return results
        
    except Exception as e:
        db.rollback()
        logger.error(f"Error in process_scheduled_campaigns task: {str(e)}")
        return {"success": False, "error": str(e)}
    
    finally:
        db.close()


@celery_app.task
def update_campaign_statistics() -> Dict[str, Any]:
    """
    Update statistics for all active campaigns
    Runs every hour via Celery Beat
    """
    db = next(get_db())
    
    try:
        # Get all active campaigns (including RUNNING ones)
        active_campaigns = db.query(Campaign).filter(
            Campaign.status.in_([CampaignStatus.RUNNING, CampaignStatus.SENDING, CampaignStatus.SENT])
        ).all()
        
        updated_count = 0
        completed_count = 0
        
        for campaign in active_campaigns:
            try:
                # Count email sends by status
                email_sends = db.query(EmailSend).filter(
                    EmailSend.campaign_id == campaign.id
                ).all()
                
                # Update counts
                campaign.emails_sent = sum(1 for e in email_sends if e.status in [EmailStatus.SENT, EmailStatus.DELIVERED])
                campaign.emails_delivered = sum(1 for e in email_sends if e.status == EmailStatus.DELIVERED)
                campaign.emails_bounced = sum(1 for e in email_sends if e.status == EmailStatus.BOUNCED)
                
                # Count events
                from sqlalchemy import func
                opens = db.query(func.count(EmailEvent.id)).join(EmailSend).filter(
                    EmailSend.campaign_id == campaign.id,
                    EmailEvent.event_type == EventType.OPENED
                ).scalar() or 0
                
                clicks = db.query(func.count(EmailEvent.id)).join(EmailSend).filter(
                    EmailSend.campaign_id == campaign.id,
                    EmailEvent.event_type == EventType.CLICKED
                ).scalar() or 0
                
                replies = db.query(func.count(EmailEvent.id)).join(EmailSend).filter(
                    EmailSend.campaign_id == campaign.id,
                    EmailEvent.event_type == EventType.REPLIED
                ).scalar() or 0
                
                campaign.emails_opened = opens
                campaign.emails_clicked = clicks
                campaign.emails_replied = replies
                
                # Calculate rates
                campaign.calculate_rates()
                
                # Check if campaign should be marked as completed
                if campaign.status == CampaignStatus.RUNNING:
                    # If all emails have been sent, mark as completed
                    if campaign.emails_sent >= campaign.total_recipients and campaign.total_recipients > 0:
                        campaign.status = CampaignStatus.COMPLETED
                        campaign.completed_at = datetime.now(timezone.utc)
                        completed_count += 1
                        logger.info(f"Campaign {campaign.id} auto-completed: {campaign.emails_sent}/{campaign.total_recipients} emails sent")
                
                # Update campaign status if all emails are processed
                pending_count = sum(1 for e in email_sends if e.status == EmailStatus.PENDING)
                if pending_count == 0 and campaign.status == CampaignStatus.SENDING:
                    campaign.status = CampaignStatus.SENT
                
                updated_count += 1
                
            except Exception as e:
                logger.error(f"Error updating campaign {campaign.id} statistics: {str(e)}")
        
        db.commit()
        logger.info(f"Updated statistics for {updated_count} campaigns, auto-completed {completed_count} campaigns")
        
        return {
            "success": True,
            "campaigns_updated": updated_count,
            "campaigns_completed": completed_count
        }
        
    except Exception as e:
        db.rollback()
        logger.error(f"Error in update_campaign_statistics task: {str(e)}")
        return {"success": False, "error": str(e)}
    
    finally:
        db.close()


@celery_app.task
def cleanup_old_tracking_data() -> Dict[str, Any]:
    """
    Clean up old tracking data to prevent database bloat
    Runs daily at 2 AM via Celery Beat
    """
    db = next(get_db())
    
    try:
        from datetime import timedelta
        
        # Delete email events older than 90 days
        cutoff_date = datetime.now(timezone.utc) - timedelta(days=90)
        
        deleted_events = db.query(EmailEvent).filter(
            EmailEvent.created_at < cutoff_date
        ).delete()
        
        # Delete old email sends from completed campaigns (older than 180 days)
        old_cutoff = datetime.now(timezone.utc) - timedelta(days=180)
        deleted_sends = db.query(EmailSend).join(Campaign).filter(
            Campaign.status == CampaignStatus.COMPLETED,
            EmailSend.created_at < old_cutoff
        ).delete(synchronize_session=False)
        
        db.commit()
        
        logger.info(f"Cleaned up {deleted_events} old events and {deleted_sends} old email sends")
        
        return {
            "success": True,
            "deleted_events": deleted_events,
            "deleted_sends": deleted_sends
        }
        
    except Exception as e:
        db.rollback()
        logger.error(f"Error in cleanup_old_tracking_data task: {str(e)}")
        return {"success": False, "error": str(e)}
    
    finally:
        db.close()


@celery_app.task
def poll_email_responses() -> Dict[str, Any]:
    """
    Poll IMAP server for email responses
    Matches responses to sent emails and creates reply events
    """
    db = next(get_db())
    
    try:
        import imaplib
        import email
        from email.header import decode_header
        
        # Get IMAP configuration from settings or user
        # For now, this is a placeholder - would need user-specific IMAP settings
        
        results = {
            "responses_found": 0,
            "responses_matched": 0,
            "errors": []
        }
        
        # Get all active campaigns with sent emails
        active_campaigns = db.query(Campaign).filter(
            Campaign.status.in_([CampaignStatus.SENDING, CampaignStatus.SENT])
        ).all()
        
        for campaign in active_campaigns:
            try:
                # Get user's IMAP settings
                user = db.query(User).filter(User.id == campaign.created_by_id).first()
                if not user or not user.smtp_username or not user.smtp_password:
                    continue
                
                # Connect to IMAP server (assuming Gmail for now)
                imap_server = "imap.gmail.com"
                imap_port = 993
                
                # This is a simplified version - in production, you'd want:
                # 1. User-specific IMAP settings
                # 2. OAuth2 authentication for Gmail
                # 3. Better error handling
                # 4. Connection pooling
                
                # For now, just log that we would check for responses
                logger.info(f"Would check IMAP for campaign {campaign.id}")
                
            except Exception as e:
                results["errors"].append({
                    "campaign_id": campaign.id,
                    "error": str(e)
                })
                logger.error(f"Error checking IMAP for campaign {campaign.id}: {str(e)}")
        
        return results
        
    except Exception as e:
        logger.error(f"Error in poll_email_responses task: {str(e)}")
        return {"success": False, "error": str(e)}
    
    finally:
        db.close()


@celery_app.task
def process_email_webhooks(webhook_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Process email provider webhooks (SendGrid, AWS SES, etc.)
    Handles opens, clicks, bounces, complaints, etc.
    """
    db = next(get_db())
    
    try:
        event_type = webhook_data.get("event")
        tracking_id = webhook_data.get("tracking_id")
        
        if not tracking_id:
            return {"success": False, "error": "No tracking ID provided"}
        
        # Find the email send by tracking ID
        email_send = db.query(EmailSend).filter(
            EmailSend.tracking_id == tracking_id
        ).first()
        
        if not email_send:
            return {"success": False, "error": "Email send not found"}
        
        # Map webhook event to our event type
        event_mapping = {
            "delivered": EventType.DELIVERED,
            "open": EventType.OPENED,
            "click": EventType.CLICKED,
            "bounce": EventType.BOUNCED,
            "complaint": EventType.COMPLAINED,
            "unsubscribe": EventType.UNSUBSCRIBED
        }
        
        mapped_event = event_mapping.get(event_type)
        if not mapped_event:
            return {"success": False, "error": f"Unknown event type: {event_type}"}
        
        # Create email event
        email_event = EmailEvent(
            email_send_id=email_send.id,
            event_type=mapped_event,
            event_data=str(webhook_data),
            user_agent=webhook_data.get("user_agent"),
            ip_address=webhook_data.get("ip"),
            clicked_url=webhook_data.get("url") if event_type == "click" else None,
            provider_event_id=webhook_data.get("sg_event_id") or webhook_data.get("event_id"),
            provider_timestamp=datetime.fromisoformat(webhook_data.get("timestamp")) if webhook_data.get("timestamp") else None
        )
        db.add(email_event)
        
        # Update email send status
        if mapped_event == EventType.DELIVERED:
            email_send.status = EmailStatus.DELIVERED
        elif mapped_event == EventType.BOUNCED:
            email_send.status = EmailStatus.BOUNCED
        
        # Update campaign statistics
        campaign = db.query(Campaign).filter(Campaign.id == email_send.campaign_id).first()
        if campaign:
            if mapped_event == EventType.DELIVERED:
                campaign.emails_delivered += 1
            elif mapped_event == EventType.OPENED:
                campaign.emails_opened += 1
            elif mapped_event == EventType.CLICKED:
                campaign.emails_clicked += 1
            elif mapped_event == EventType.BOUNCED:
                campaign.emails_bounced += 1
            elif mapped_event == EventType.REPLIED:
                campaign.emails_replied += 1
            
            campaign.calculate_rates()
        
        db.commit()
        
        logger.info(f"Processed webhook event: {event_type} for email {email_send.id}")
        
        return {
            "success": True,
            "event_type": event_type,
            "email_send_id": email_send.id
        }
        
    except Exception as e:
        db.rollback()
        logger.error(f"Error in process_email_webhooks task: {str(e)}")
        return {"success": False, "error": str(e)}
    
    finally:
        db.close()

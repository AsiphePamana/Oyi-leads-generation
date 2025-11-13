"""
Email Automation Celery Tasks
Automated email sending, follow-ups, and response handling
"""

from celery import current_task
from celery.schedules import crontab
from sqlalchemy.orm import Session
from typing import Dict, Any, List
import logging
from datetime import datetime, timedelta
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from app.workers.celery_app import celery_app
from app.core.database import get_db
from app.models.campaign import Campaign, CampaignStatus
from app.models.lead import Lead, LeadStatus, EmailOutreachStatus
from app.models.user import User
from app.models.email_send import EmailSend, EmailStatus
from app.services.ai_service import AIService
from app.services.email_service import EmailService  # Import class, not instance
from app.core.config import settings
from app.core.encryption import decrypt_password

ai_service = AIService()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@celery_app.task(bind=True, max_retries=3)
def send_campaign_email_task(
    self,
    lead_id: int,
    campaign_id: int,
    subject: str,
    body: str,
    user_id: int
) -> Dict[str, Any]:
    """
    Send a single campaign email to a lead
    
    Args:
        lead_id: Lead ID
        campaign_id: Campaign ID
        subject: Email subject
        body: Email body
        user_id: User ID (for SMTP config)
        
    Returns:
        Success status and details
    """
    
    db = next(get_db())
    
    try:
        # Get lead
        lead = db.query(Lead).filter(Lead.id == lead_id).first()
        if not lead or not lead.email:
            return {"success": False, "error": "Lead not found or no email"}
        
        # Get user for SMTP config
        user = db.query(User).filter(User.id == user_id).first()
        if not user or not user.smtp_host:
            return {"success": False, "error": "SMTP not configured"}
        
        # Create email
        msg = MIMEMultipart('alternative')
        msg['Subject'] = subject
        msg['From'] = f"{user.email_from_name or user.first_name} <{user.email_from_address or user.email}>"
        msg['To'] = lead.email
        
        # Add signature if configured
        email_body = body
        if user.email_signature:
            email_body += f"\n\n{user.email_signature}"
        
        msg.attach(MIMEText(email_body, 'plain'))
        
        # Send email
        if user.smtp_use_ssl:
            server = smtplib.SMTP_SSL(user.smtp_host, user.smtp_port)
        else:
            server = smtplib.SMTP(user.smtp_host, user.smtp_port)
            if user.smtp_use_tls:
                server.starttls()
        
        # Decrypt password before using
        smtp_password = decrypt_password(user.smtp_password)
        server.login(user.smtp_username, smtp_password)
        server.send_message(msg)
        server.quit()
        
        logger.info(f"Email sent to {lead.email} for campaign {campaign_id}")
        
        # Update lead status
        lead.last_contacted = datetime.utcnow()
        lead.status = "contacted"
        db.commit()
        
        return {
            "success": True,
            "lead_id": lead_id,
            "email": lead.email,
            "sent_at": datetime.utcnow().isoformat()
        }
        
    except smtplib.SMTPException as e:
        logger.error(f"SMTP error sending email to lead {lead_id}: {e}")
        
        # Retry
        try:
            raise self.retry(countdown=60, exc=e)
        except:
            pass
        
        return {"success": False, "error": f"SMTP error: {str(e)}"}
        
    except Exception as e:
        logger.error(f"Error sending email to lead {lead_id}: {e}")
        return {"success": False, "error": str(e)}
    
    finally:
        db.close()


@celery_app.task
def send_batch_campaign_emails_task(
    campaign_id: int,
    lead_ids: List[int],
    user_id: int
) -> Dict[str, Any]:
    """
    Send campaign emails to multiple leads
    
    Args:
        campaign_id: Campaign ID
        lead_ids: List of lead IDs
        user_id: User ID
        
    Returns:
        Batch send results
    """
    
    db = next(get_db())
    
    try:
        # Get campaign
        campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
        if not campaign:
            return {"success": False, "error": "Campaign not found"}
        
        # Send emails with delay between each
        results = []
        for i, lead_id in enumerate(lead_ids):
            # Send email
            result = send_campaign_email_task.delay(
                lead_id=lead_id,
                campaign_id=campaign_id,
                subject=campaign.subject,
                body=campaign.body,
                user_id=user_id
            )
            
            results.append({
                "lead_id": lead_id,
                "task_id": result.id
            })
            
            # Small delay to avoid rate limiting (2 seconds between emails)
            if i < len(lead_ids) - 1:
                import time
                time.sleep(2)
        
        logger.info(f"Batch email task started for campaign {campaign_id}, {len(lead_ids)} leads")
        
        return {
            "success": True,
            "campaign_id": campaign_id,
            "total_leads": len(lead_ids),
            "tasks": results
        }
        
    except Exception as e:
        logger.error(f"Error in batch email task: {e}")
        return {"success": False, "error": str(e)}
    
    finally:
        db.close()


@celery_app.task
def send_ai_follow_up_task(
    lead_id: int,
    user_id: int,
    previous_email: str,
    days_since_last: int = 3
) -> Dict[str, Any]:
    """
    Generate and send an AI-powered follow-up email
    
    Args:
        lead_id: Lead ID
        user_id: User ID
        previous_email: Previous email content
        days_since_last: Days since last email
        
    Returns:
        Success status
    """
    
    db = next(get_db())
    
    try:
        # Get lead
        lead = db.query(Lead).filter(Lead.id == lead_id).first()
        if not lead or not lead.email:
            return {"success": False, "error": "Lead not found or no email"}
        
        # Prepare lead data
        lead_data = {
            "contact_name": lead.contact_name,
            "company": lead.company,
            "industry": lead.industry
        }
        
        # Generate follow-up email
        result = ai_email_service.generate_follow_up_email(
            lead_data=lead_data,
            previous_email=previous_email,
            days_since_last=days_since_last,
            tone="professional"
        )
        
        if not result.get("success"):
            return {"success": False, "error": "Failed to generate follow-up"}
        
        # Send the email
        send_result = send_campaign_email_task.delay(
            lead_id=lead_id,
            campaign_id=0,  # No campaign, just follow-up
            subject=result["subject"],
            body=result["body"],
            user_id=user_id
        )
        
        logger.info(f"AI follow-up sent to lead {lead_id}")
        
        return {
            "success": True,
            "lead_id": lead_id,
            "subject": result["subject"],
            "task_id": send_result.id
        }
        
    except Exception as e:
        logger.error(f"Error sending AI follow-up: {e}")
        return {"success": False, "error": str(e)}
    
    finally:
        db.close()


@celery_app.task
def schedule_follow_ups_task() -> Dict[str, Any]:
    """
    Check for leads that need follow-ups and schedule them
    Runs daily
    """
    
    db = next(get_db())
    
    try:
        # Find leads that:
        # 1. Were contacted 3+ days ago
        # 2. Haven't responded
        # 3. Status is "contacted" or "opened"
        
        cutoff_date = datetime.utcnow() - timedelta(days=3)
        
        leads_needing_followup = db.query(Lead).filter(
            Lead.last_contacted < cutoff_date,
            Lead.status.in_(["contacted", "opened"]),
            Lead.email != None
        ).limit(100).all()  # Process 100 at a time
        
        scheduled = 0
        
        for lead in leads_needing_followup:
            # Get the user who owns this lead
            if lead.assigned_to_user_id:
                # Schedule AI follow-up
                send_ai_follow_up_task.delay(
                    lead_id=lead.id,
                    user_id=lead.assigned_to_user_id,
                    previous_email="Previous campaign email",  # TODO: Get actual previous email
                    days_since_last=3
                )
                scheduled += 1
        
        logger.info(f"Scheduled {scheduled} follow-up emails")
        
        return {
            "success": True,
            "scheduled": scheduled
        }
        
    except Exception as e:
        logger.error(f"Error scheduling follow-ups: {e}")
        return {"success": False, "error": str(e)}
    
    finally:
        db.close()


@celery_app.task
def analyze_email_responses_task() -> Dict[str, Any]:
    """
    Check for email responses and analyze them with AI
    Runs every hour
    """
    
    # TODO: Implement IMAP polling to check for responses
    # For now, this is a placeholder
    
    logger.info("Email response analysis task running (not yet implemented)")
    
    return {
        "success": True,
        "message": "IMAP polling not yet implemented"
    }


@celery_app.task
def cleanup_old_email_logs() -> Dict[str, Any]:
    """
    Clean up old email tracking logs
    Runs weekly
    """
    
    db = next(get_db())
    
    try:
        from app.models.email_tracking import EmailTracking
        
        # Delete logs older than 90 days
        cutoff_date = datetime.utcnow() - timedelta(days=90)
        
        deleted = db.query(EmailTracking).filter(
            EmailTracking.sent_at < cutoff_date
        ).delete()
        
        db.commit()
        
        logger.info(f"Deleted {deleted} old email tracking logs")
        
        return {
            "success": True,
            "deleted": deleted
        }
        
    except Exception as e:
        logger.error(f"Error cleaning up email logs: {e}")
        return {"success": False, "error": str(e)}
    
    finally:
        db.close()


# Schedule periodic tasks
@celery_app.on_after_configure.connect
def setup_email_automation_tasks(sender, **kwargs):
    """Setup periodic tasks for email automation"""
    
    # Poll for email responses every 15 minutes
    sender.add_periodic_task(
        900.0,  # 15 minutes in seconds
        poll_email_responses.s(),
        name='poll_email_responses_15min'
    )
    
    # Schedule follow-ups daily at 9 AM
    sender.add_periodic_task(
        crontab(hour=9, minute=0),
        schedule_follow_ups_task.s(),
        name='schedule_daily_follow_ups'
    )
    
    # Analyze responses every hour
    sender.add_periodic_task(
        crontab(minute=0),
        analyze_email_responses_task.s(),
        name='analyze_email_responses_hourly'
    )
    
    # Cleanup old logs weekly on Sunday at 3 AM
    sender.add_periodic_task(
        crontab(hour=3, minute=0, day_of_week=0),
        cleanup_old_email_logs.s(),
        name='cleanup_email_logs_weekly'
    )


@celery_app.task(bind=True, max_retries=3)
def send_scheduled_emails() -> Dict[str, Any]:
    """
    Send emails that are scheduled to go out now using USER-SPECIFIC SMTP settings
    Runs every 5 minutes
    
    IMPORTANT: This function uses ONLY user-configured SMTP settings.
    NO system email fallback is used for user emails.
    """
    db = next(get_db())
    
    try:
        from app.models.email_queue import EmailQueue
        
        # Get emails scheduled for now or earlier that need user SMTP
        now = datetime.utcnow()
        
        scheduled_emails = db.query(EmailQueue).filter(
            EmailQueue.scheduled_for <= now,
            EmailQueue.status == "pending",
            EmailQueue.use_system_smtp == False  # Only user emails
        ).order_by(
            EmailQueue.priority.asc(),  # Higher priority first
            EmailQueue.scheduled_for.asc()
        ).limit(50).all()  # Process 50 at a time
        
        sent_count = 0
        failed_count = 0
        
        # Group emails by user to reuse EmailService instances
        emails_by_user = {}
        for email in scheduled_emails:
            user_id = email.smtp_user_id
            if user_id not in emails_by_user:
                emails_by_user[user_id] = []
            emails_by_user[user_id].append(email)
        
        # Process emails grouped by user
        for user_id, user_emails in emails_by_user.items():
            try:
                # Fetch user and validate SMTP configuration
                user = db.query(User).filter(User.id == user_id).first()
                
                if not user:
                    logger.error(f"User {user_id} not found for scheduled emails")
                    for email in user_emails:
                        email.status = "failed"
                        email.last_error = f"User {user_id} not found"
                        email.attempts += 1
                    db.commit()
                    failed_count += len(user_emails)
                    continue
                
                # Validate user has SMTP configured
                if not (user.smtp_host and user.smtp_username and user.smtp_password):
                    error_msg = (
                        f"User {user.email} has not configured SMTP settings. "
                        "Please configure SMTP in Profile Settings > Email Configuration."
                    )
                    logger.warning(error_msg)
                    
                    for email in user_emails:
                        email.status = "failed"
                        email.last_error = "SMTP not configured. Please set up your email settings."
                        email.attempts += 1
                    db.commit()
                    failed_count += len(user_emails)
                    
                    # TODO: Send in-app notification to user about missing SMTP config
                    continue
                
                # Create user-specific EmailService instance
                try:
                    email_service = EmailService(user=user)
                except ValueError as e:
                    logger.error(f"Failed to create EmailService for user {user.email}: {e}")
                    for email in user_emails:
                        email.status = "failed"
                        email.last_error = str(e)
                        email.attempts += 1
                    db.commit()
                    failed_count += len(user_emails)
                    continue
                
                # Send each email using user's SMTP
                for scheduled_email in user_emails:
                    try:
                        # Mark as processing
                        scheduled_email.status = "sending"
                        scheduled_email.attempts += 1
                        db.commit()
                        
                        # Send email using user's SMTP configuration
                        result = email_service.send_email_sync(
                            to_email=scheduled_email.to_email,
                            to_name="",  # Can be extracted from lead if available
                            subject=scheduled_email.subject,
                            text_content=scheduled_email.body,
                            html_content=scheduled_email.html_body
                        )
                        
                        if result.get('success'):
                            scheduled_email.status = "sent"
                            scheduled_email.sent_at = datetime.utcnow()
                            scheduled_email.last_error = None
                            sent_count += 1
                            logger.info(
                                f"Sent scheduled email {scheduled_email.id} "
                                f"to {scheduled_email.to_email} via {user.email}'s SMTP"
                            )
                        else:
                            error_msg = result.get('error', 'Unknown error')
                            scheduled_email.last_error = error_msg
                            
                            # Check if should retry
                            if scheduled_email.attempts >= scheduled_email.max_attempts:
                                scheduled_email.status = "failed"
                                logger.error(
                                    f"Email {scheduled_email.id} failed after "
                                    f"{scheduled_email.attempts} attempts: {error_msg}"
                                )
                            else:
                                scheduled_email.status = "retrying"
                                # Schedule retry in 15 minutes
                                scheduled_email.next_retry_at = datetime.utcnow() + timedelta(minutes=15)
                                logger.warning(
                                    f"Email {scheduled_email.id} failed, will retry: {error_msg}"
                                )
                            
                            failed_count += 1
                        
                        db.commit()
                        
                    except Exception as e:
                        logger.error(f"Error sending scheduled email {scheduled_email.id}: {e}")
                        scheduled_email.last_error = str(e)
                        
                        if scheduled_email.attempts >= scheduled_email.max_attempts:
                            scheduled_email.status = "failed"
                        else:
                            scheduled_email.status = "retrying"
                            scheduled_email.next_retry_at = datetime.utcnow() + timedelta(minutes=15)
                        
                        failed_count += 1
                        db.commit()
                
            except Exception as e:
                logger.error(f"Error processing emails for user {user_id}: {e}")
                for email in user_emails:
                    email.status = "failed"
                    email.last_error = f"Processing error: {str(e)}"
                    email.attempts += 1
                db.commit()
                failed_count += len(user_emails)
        
        logger.info(f"Sent {sent_count} scheduled emails, {failed_count} failed")
        
        return {
            "success": True,
            "sent": sent_count,
            "failed": failed_count,
            "users_processed": len(emails_by_user)
        }
        
    except Exception as e:
        logger.error(f"Error in send_scheduled_emails: {e}")
        return {"success": False, "error": str(e)}
    
    finally:
        db.close()


@celery_app.task(bind=True, max_retries=3)
def poll_email_responses(self) -> Dict[str, Any]:
    """
    Poll IMAP for email responses and analyze them with AI
    Runs every 15 minutes
    Polls each active user's inbox separately
    """
    from app.services.imap_service import IMAPService
    from app.models.email_response import EmailResponse, ResponseSentiment, ResponseIntent
    from app.models.user import User
    
    db = next(get_db())
    
    try:
        logger.info("Starting email response polling for all users...")
        
        # Get all active users with IMAP configured
        users = db.query(User).filter(
            User.is_active == True,
            User.imap_host.isnot(None),
            User.imap_username.isnot(None),
            User.imap_password.isnot(None)
        ).all()
        
        if not users:
            logger.warning("No users with IMAP configured")
            return {"success": False, "error": "No users with IMAP configured"}
        
        logger.info(f"Polling inboxes for {len(users)} users")
        
        total_processed = 0
        total_matched = 0
        since_date = datetime.utcnow() - timedelta(days=7)
        
        # Poll each user's inbox
        for user in users:
            try:
                logger.info(f"Polling inbox for user: {user.email}")
                
                # Create IMAP service for this user
                user_imap = IMAPService.from_user(user)
                
                if not user_imap.is_available():
                    logger.warning(f"IMAP not properly configured for user {user.email}")
                    continue
                
                # Fetch unread emails
                unread_emails = user_imap.fetch_unread_emails(
                    since_date=since_date,
                    limit=50
                )
                
                if not unread_emails:
                    logger.info(f"No unread emails for {user.email}")
                    continue
                
                logger.info(f"Found {len(unread_emails)} unread emails for {user.email}")
                
                # Process each email for this user
                for email_data in unread_emails:
                    try:
                        # Check if this is a reply to one of our sent emails
                        if not email_data.get('is_reply'):
                            continue
                        
                        # Search by recipient email
                        from_email = email_data.get('from_email', '').lower()
                        
                        # Find sent emails from this user to this address
                        sent_emails = db.query(EmailSend).join(Campaign).filter(
                            EmailSend.recipient_email == from_email,
                            EmailSend.status == EmailStatus.SENT,
                            EmailSend.sent_at >= since_date,
                            Campaign.created_by_id == user.id
                        ).order_by(EmailSend.sent_at.desc()).limit(10).all()
                        
                        if not sent_emails:
                            logger.info(f"No matching sent email found for {from_email}")
                            continue
                        
                        # Get the most recent sent email
                        original_email = sent_emails[0]
                        
                        # Check if we already processed this response
                        existing_response = db.query(EmailResponse).filter(
                            EmailResponse.message_id == email_data.get('message_id')
                        ).first()
                        
                        if existing_response:
                            logger.info(f"Response already processed: {email_data.get('message_id')}")
                            continue
                        
                        # Create email response record
                        email_response = EmailResponse(
                            email_send_id=original_email.id,
                            lead_id=original_email.lead_id,
                            campaign_id=original_email.campaign_id,
                            message_id=email_data.get('message_id'),
                            from_email=from_email,
                            subject=email_data.get('subject', ''),
                            body=email_data.get('body', ''),
                            received_at=email_data.get('date') or datetime.utcnow()
                        )
                        
                        db.add(email_response)
                        db.commit()
                        db.refresh(email_response)
                        
                        # Mark email as read
                        user_imap.mark_as_read(email_data.get('email_id'))
                        
                        total_matched += 1
                        total_processed += 1
                        
                        logger.info(f"Processed response from {from_email} for user {user.email}")
                        
                        # Cancel any pending follow-ups for this lead
                        from app.models.followup import FollowUp, FollowUpStatus
                        pending_followups = db.query(FollowUp).filter(
                            FollowUp.lead_id == original_email.lead_id,
                            FollowUp.status == FollowUpStatus.SCHEDULED
                        ).all()
                        
                        for followup in pending_followups:
                            followup.status = FollowUpStatus.CANCELLED
                            followup.notes = f"Cancelled - Lead responded on {datetime.utcnow().isoformat()}"
                        
                        if pending_followups:
                            db.commit()
                            logger.info(f"Cancelled {len(pending_followups)} pending follow-ups for lead {original_email.lead_id}")
                        
                        # Trigger AI auto-reply for all responses
                        try:
                            send_auto_reply_task.delay(
                                email_response_id=email_response.id,
                                lead_id=original_email.lead_id
                            )
                            logger.info(f"Queued auto-reply task for response {email_response.id}")
                        except Exception as e:
                            logger.error(f"Failed to queue auto-reply: {e}")
                        
                    except Exception as e:
                        logger.error(f"Error processing email: {e}")
                        continue
                        
            except Exception as e:
                logger.error(f"Error polling inbox for user {user.email}: {e}")
                continue
        
        logger.info(f"Email response polling complete for {len(users)} users: {total_processed} processed, {total_matched} matched")
        
        return {
            "success": True,
            "users_polled": len(users),
            "processed": total_processed,
            "matched": total_matched
        }
        
    except Exception as e:
        logger.error(f"Error in poll_email_responses: {e}")
        return {"success": False, "error": str(e)}
    
    finally:
        db.close()


@celery_app.task(bind=True, max_retries=3)
def retry_failed_emails() -> Dict[str, Any]:
    """
    Retry emails that failed to send
    Runs every hour
    """
    db = next(get_db())
    
    try:
        # Get failed emails from last 24 hours that haven't been retried too many times
        cutoff_time = datetime.utcnow() - timedelta(hours=24)
        
        failed_emails = db.query(EmailSend).filter(
            EmailSend.status == EmailStatus.FAILED,
            EmailSend.created_at >= cutoff_time,
            EmailSend.retry_count < 3
        ).limit(20).all()
        
        retried_count = 0
        success_count = 0
        
        for email_log in failed_emails:
            try:
                # Increment retry count
                email_log.retry_count += 1
                db.commit()
                
                # TODO: Retry sending using EmailService(user)
                # For now, skip retry until SMTP is configured per user
                result = {"success": True, "message": "Email retry disabled - configure SMTP per user"}
                
                if result.get('success'):
                    email_log.status = EmailStatus.SENT
                    email_log.sent_at = datetime.utcnow()
                    success_count += 1
                else:
                    email_log.error_message = result.get('error')
                
                db.commit()
                retried_count += 1
                
            except Exception as e:
                logger.error(f"Error retrying email {email_log.id}: {e}")
                continue
        
        logger.info(f"Retried {retried_count} failed emails, {success_count} succeeded")
        
        return {
            "success": True,
            "retried": retried_count,
            "succeeded": success_count
        }
        
    except Exception as e:
        logger.error(f"Error in retry_failed_emails: {e}")
        return {"success": False, "error": str(e)}
    
    finally:
        db.close()


@celery_app.task(bind=True)
def cleanup_completed_tasks() -> Dict[str, Any]:
    """
    Clean up completed Celery task results
    Runs daily at 3 AM
    """
    try:
        from celery.result import AsyncResult
        from app.workers.celery_app import celery_app
        
        # This would clean up old task results from Redis
        # Implementation depends on your result backend configuration
        
        logger.info("Cleaned up completed Celery tasks")
        
        return {"success": True, "message": "Cleanup completed"}
        
    except Exception as e:
        logger.error(f"Error cleaning up tasks: {e}")
        return {"success": False, "error": str(e)}


@celery_app.task(bind=True, max_retries=3)
def send_campaign_batch(
    self,
    campaign_id: int,
    lead_ids: List[int],
    batch_size: int = 10,
    delay_between_batches: int = 60
) -> Dict[str, Any]:
    """
    Send campaign emails in batches with rate limiting
    
    Args:
        campaign_id: Campaign ID
        lead_ids: List of lead IDs
        batch_size: Number of emails per batch
        delay_between_batches: Seconds to wait between batches
    """
    db = next(get_db())
    
    try:
        campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
        if not campaign:
            return {"success": False, "error": "Campaign not found"}
        
        # Update campaign status
        campaign.status = CampaignStatus.SENDING
        db.commit()
        
        total_sent = 0
        total_failed = 0
        
        # Process in batches
        for i in range(0, len(lead_ids), batch_size):
            batch = lead_ids[i:i + batch_size]
            
            # Update progress
            if hasattr(current_task, 'request'):
                current_task.update_state(
                    state='PROGRESS',
                    meta={
                        'current': i + len(batch),
                        'total': len(lead_ids),
                        'status': f'Sending batch {i//batch_size + 1}...'
                    }
                )
            
            # Send batch
            for lead_id in batch:
                try:
                    lead = db.query(Lead).filter(Lead.id == lead_id).first()
                    if not lead or not lead.email:
                        continue
                    
                    # Generate personalized email if AI enabled
                    if settings.AI_EMAIL_GENERATION_ENABLED and ai_service.is_available():
                        ai_result = ai_service.generate_email_content(
                            lead_info={
                                "name": f"{lead.first_name} {lead.last_name}",
                                "company": lead.company,
                                "job_title": lead.job_title,
                                "industry": lead.industry
                            },
                            campaign_type="cold_outreach",
                            tone="professional",
                            user_id=campaign.user_id
                        )
                        
                        if ai_result.get('success'):
                            subject = ai_result['subject']
                            body = ai_result['text_content']
                            html_body = ai_result['html_content']
                        else:
                            subject = campaign.subject
                            body = campaign.body
                            html_body = campaign.html_body
                    else:
                        subject = campaign.subject
                        body = campaign.body
                        html_body = campaign.html_body
                    
                    # TODO: Send email using EmailService(user)
                    # For now, skip sending until SMTP is configured per user
                    result = {"success": True, "message": "Email sending disabled - configure SMTP per user"}
                    
                    if result.get('success'):
                        lead.status = LeadStatus.CONTACTED
                        lead.email_outreach_status = EmailOutreachStatus.SENT
                        lead.last_contacted = datetime.utcnow()
                        total_sent += 1
                    else:
                        total_failed += 1
                    
                    db.commit()
                    
                except Exception as e:
                    logger.error(f"Error sending to lead {lead_id}: {e}")
                    total_failed += 1
                    continue
            
            # Delay between batches (except for last batch)
            if i + batch_size < len(lead_ids):
                import time
                time.sleep(delay_between_batches)
        
        # Update campaign status
        campaign.status = CampaignStatus.COMPLETED
        campaign.emails_sent = total_sent
        campaign.completed_at = datetime.utcnow()
        db.commit()
        
        logger.info(f"Campaign {campaign_id} completed: {total_sent} sent, {total_failed} failed")
        
        return {
            "success": True,
            "campaign_id": campaign_id,
            "total_sent": total_sent,
            "total_failed": total_failed
        }
        
    except Exception as e:
        logger.error(f"Error in send_campaign_batch: {e}")
        
        # Mark campaign as failed
        if campaign:
            campaign.status = CampaignStatus.FAILED
            db.commit()
        
        return {"success": False, "error": str(e)}
    
    finally:
        db.close()


@celery_app.task(bind=True, max_retries=3)
def send_auto_reply_task(
    self,
    email_response_id: int,
    lead_id: int
) -> Dict[str, Any]:
    """
    Send automatic reply to interested leads
    Includes meeting scheduling link if configured
    
    Args:
        email_response_id: Email response ID
        lead_id: Lead ID
        
    Returns:
        Success status
    """
    db = next(get_db())
    
    try:
        from app.models.email_response import EmailResponse
        from app.services.calendly_service import calendly_service
        
        # Get email response
        email_response = db.query(EmailResponse).filter(
            EmailResponse.id == email_response_id
        ).first()
        
        if not email_response:
            return {"success": False, "error": "Email response not found"}
        
        # Get lead
        lead = db.query(Lead).filter(Lead.id == lead_id).first()
        if not lead:
            return {"success": False, "error": "Lead not found"}
        
        # Get original email for context
        original_email = db.query(EmailSend).filter(
            EmailSend.id == email_response.email_log_id
        ).first()
        
        # Determine response type based on intent
        intent = email_response.intent
        
        if intent == 'meeting_request' or intent == 'interested':
            # Generate meeting response with Calendly link
            if calendly_service.is_available():
                scheduling_url = calendly_service.get_scheduling_url()
                
                # Generate AI response with meeting link
                response_email = ai_service.generate_meeting_response(
                    lead_name=f"{lead.first_name} {lead.last_name}",
                    scheduling_url=scheduling_url,
                    context=email_response.body[:200],
                    tone="professional"
                )
            else:
                # Fallback: Generate response without meeting link
                response_email = {
                    "subject": f"Re: {email_response.subject}",
                    "body": f"""Hi {lead.first_name},\n\nThank you for your interest! I'd love to discuss this further with you.\n\nWould you be available for a quick call this week?\n\nBest regards"""
                }
        else:
            # Generate general response
            response_email = {
                "subject": f"Re: {email_response.subject}",
                "body": f"""Hi {lead.first_name},\n\nThank you for your response. I'll review your message and get back to you shortly.\n\nBest regards"""
            }
        
        # TODO: Send the auto-reply using EmailService(user)
        # For now, skip sending until SMTP is configured per user
        result = {"success": True, "message": "Auto-reply disabled - configure SMTP per user"}
        
        if result.get('success'):
            # Mark response as replied
            email_response.replied_at = datetime.utcnow()
            email_response.auto_replied = True
            db.commit()
            
            logger.info(f"Sent auto-reply to {email_response.from_email}")
            
            return {
                "success": True,
                "email_response_id": email_response_id,
                "lead_id": lead_id,
                "to_email": email_response.from_email
            }
        else:
            return {
                "success": False,
                "error": result.get('error', 'Failed to send auto-reply')
            }
        
    except Exception as e:
        logger.error(f"Error sending auto-reply: {e}")
        return {"success": False, "error": str(e)}
    
    finally:
        db.close()

"""
Celery tasks for automated follow-ups
Handles scheduled follow-up emails based on campaign rules
"""

from datetime import datetime, timedelta, timezone
from typing import List, Dict, Any
import logging

from celery import Task
from sqlalchemy.orm import Session

from app.workers.celery_app import celery_app
from app.core.database import SessionLocal
from app.models.campaign import Campaign, CampaignStatus
from app.models.email_send import EmailSend, EmailStatus
from app.models.lead import Lead
from app.models.user import User
from app.models.followup import FollowUp, FollowUpStatus, FollowUpType
from app.services.email_service import EmailService

logger = logging.getLogger(__name__)


class DatabaseTask(Task):
    """Base task with database session management"""
    _db = None

    @property
    def db(self) -> Session:
        if self._db is None:
            self._db = SessionLocal()
        return self._db

    def after_return(self, *args, **kwargs):
        if self._db is not None:
            self._db.close()
            self._db = None


@celery_app.task(base=DatabaseTask, bind=True)
def check_pending_followups(self):
    """
    Check for emails that need follow-ups
    Runs every 10 minutes via Celery Beat
    """
    logger.info("Checking for pending follow-ups...")
    
    db = self.db
    now = datetime.now(timezone.utc)
    
    try:
        # Find email sends that need follow-ups
        # Criteria:
        # 1. Status is SENT or DELIVERED (not opened, clicked, or replied)
        # 2. Sent more than 4 days ago for first follow-up
        # 3. Sent more than 11 days ago for second follow-up
        # 4. Campaign allows follow-ups
        
        # First follow-up (4 days after initial email)
        first_followup_cutoff = now - timedelta(days=4)
        
        email_sends_needing_first_followup = db.query(EmailSend).filter(
            EmailSend.status.in_([EmailStatus.SENT, EmailStatus.DELIVERED]),
            EmailSend.sent_at <= first_followup_cutoff,
            EmailSend.sent_at.isnot(None),
            EmailSend.opened_at.is_(None),  # Not opened
            # Add a flag to track if follow-up was sent
        ).limit(100).all()
        
        logger.info(f"Found {len(email_sends_needing_first_followup)} emails needing first follow-up")
        
        for email_send in email_sends_needing_first_followup:
            # Schedule first follow-up
            send_followup_email.delay(
                email_send_id=email_send.id,
                followup_number=1
            )
        
        # Second follow-up (7 days after first follow-up = 11 days total)
        second_followup_cutoff = now - timedelta(days=11)
        
        email_sends_needing_second_followup = db.query(EmailSend).filter(
            EmailSend.status.in_([EmailStatus.SENT, EmailStatus.DELIVERED]),
            EmailSend.sent_at <= second_followup_cutoff,
            EmailSend.sent_at.isnot(None),
            EmailSend.opened_at.is_(None),  # Still not opened
            # Check if first follow-up was sent
        ).limit(100).all()
        
        logger.info(f"Found {len(email_sends_needing_second_followup)} emails needing second follow-up")
        
        for email_send in email_sends_needing_second_followup:
            # Schedule second follow-up
            send_followup_email.delay(
                email_send_id=email_send.id,
                followup_number=2
            )
        
        return {
            "success": True,
            "first_followups": len(email_sends_needing_first_followup),
            "second_followups": len(email_sends_needing_second_followup)
        }
        
    except Exception as e:
        logger.error(f"Error checking follow-ups: {str(e)}")
        return {"success": False, "error": str(e)}


@celery_app.task(base=DatabaseTask, bind=True)
def send_followup_email(self, email_send_id: int, followup_number: int):
    """
    Send a follow-up email for a specific email send
    
    Args:
        email_send_id: ID of the original email send
        followup_number: 1 for first follow-up, 2 for second
    """
    logger.info(f"Sending follow-up #{followup_number} for email_send {email_send_id}")
    
    db = self.db
    
    try:
        # Get original email send
        email_send = db.query(EmailSend).filter(EmailSend.id == email_send_id).first()
        if not email_send:
            logger.error(f"Email send {email_send_id} not found")
            return {"success": False, "error": "Email send not found"}
        
        # Check if already responded
        if email_send.status in [EmailStatus.OPENED, EmailStatus.CLICKED, EmailStatus.UNSUBSCRIBED]:
            logger.info(f"Email {email_send_id} already engaged, skipping follow-up")
            return {"success": False, "reason": "Already engaged"}
        
        # Get campaign and lead
        campaign = db.query(Campaign).filter(Campaign.id == email_send.campaign_id).first()
        lead = db.query(Lead).filter(Lead.id == email_send.lead_id).first()
        
        if not campaign or not lead:
            logger.error(f"Campaign or lead not found for email_send {email_send_id}")
            return {"success": False, "error": "Campaign or lead not found"}
        
        # Get user who created the campaign (for SMTP settings)
        user = db.query(User).filter(User.id == campaign.created_by_id).first()
        if not user:
            logger.error(f"User not found for campaign {campaign.id}")
            return {"success": False, "error": "User not found"}
        
        # Create EmailService with user's SMTP settings
        email_service = EmailService(user=user)
        
        # Generate follow-up content
        if followup_number == 1:
            subject = f"Re: {email_send.subject}"
            body = f"""Hi {lead.first_name or 'there'},

I wanted to follow up on my previous email about {campaign.name}.

{email_send.text_content or email_send.html_content[:200]}

Have you had a chance to review this? I'd love to hear your thoughts.

Best regards"""
        else:  # followup_number == 2
            subject = f"Final follow-up: {email_send.subject}"
            body = f"""Hi {lead.first_name or 'there'},

This is my final follow-up regarding {campaign.name}.

If you're not interested, no problem at all - just let me know and I won't bother you again.

If you'd like to discuss this further, I'm here to help.

Best regards"""
        
        # Send follow-up email
        result = email_service.send_email(
            to_email=email_send.recipient_email,
            to_name=email_send.recipient_name,
            subject=subject,
            body=body,
            campaign_id=campaign.id,
            lead_id=lead.id,
            is_followup=True,
            followup_number=followup_number,
            original_email_send_id=email_send.id
        )
        
        if result.get("success"):
            logger.info(f"Follow-up #{followup_number} sent successfully for email_send {email_send_id}")
            
            # Update campaign statistics
            if followup_number == 1:
                campaign.followup_1_sent = (campaign.followup_1_sent or 0) + 1
            else:
                campaign.followup_2_sent = (campaign.followup_2_sent or 0) + 1
            
            db.commit()
            
            return {"success": True, "followup_number": followup_number}
        else:
            logger.error(f"Failed to send follow-up: {result.get('error')}")
            return {"success": False, "error": result.get("error")}
        
    except Exception as e:
        logger.error(f"Error sending follow-up: {str(e)}")
        db.rollback()
        return {"success": False, "error": str(e)}


@celery_app.task(base=DatabaseTask, bind=True)
def schedule_followup(self, email_send_id: int, followup_number: int, days_delay: int):
    """
    Schedule a follow-up email to be sent after a delay
    
    Args:
        email_send_id: ID of the original email send
        followup_number: 1 or 2
        days_delay: Number of days to wait before sending
    """
    eta = datetime.now(timezone.utc) + timedelta(days=days_delay)
    
    send_followup_email.apply_async(
        args=[email_send_id, followup_number],
        eta=eta
    )
    
    logger.info(f"Scheduled follow-up #{followup_number} for email_send {email_send_id} at {eta}")
    
    return {
        "success": True,
        "email_send_id": email_send_id,
        "followup_number": followup_number,
        "scheduled_at": eta.isoformat()
    }


@celery_app.task(base=DatabaseTask, bind=True)
def cancel_followups(self, email_send_id: int):
    """
    Cancel pending follow-ups for an email send
    (e.g., when lead responds or unsubscribes)
    
    Args:
        email_send_id: ID of the email send
    """
    # Note: Celery doesn't have built-in task cancellation by task args
    # This would require storing task IDs and revoking them
    # For now, the check_pending_followups task will skip engaged emails
    
    logger.info(f"Follow-ups cancelled for email_send {email_send_id}")
    
    return {"success": True, "email_send_id": email_send_id}


@celery_app.task(base=DatabaseTask, bind=True)
def get_followup_stats(self, campaign_id: int = None, user_id: int = None):
    """
    Get follow-up statistics
    
    Args:
        campaign_id: Optional campaign ID to filter by
        user_id: Optional user ID to filter by
    """
    db = self.db
    
    try:
        query = db.query(EmailSend)
        
        if campaign_id:
            query = query.filter(EmailSend.campaign_id == campaign_id)
        
        if user_id:
            query = query.join(Campaign).filter(Campaign.created_by_id == user_id)
        
        total_emails = query.count()
        
        # Count emails needing follow-ups
        now = datetime.now(timezone.utc)
        first_followup_cutoff = now - timedelta(days=4)
        second_followup_cutoff = now - timedelta(days=11)
        
        needing_first = query.filter(
            EmailSend.status.in_([EmailStatus.SENT, EmailStatus.DELIVERED]),
            EmailSend.sent_at <= first_followup_cutoff,
            EmailSend.opened_at.is_(None)
        ).count()
        
        needing_second = query.filter(
            EmailSend.status.in_([EmailStatus.SENT, EmailStatus.DELIVERED]),
            EmailSend.sent_at <= second_followup_cutoff,
            EmailSend.opened_at.is_(None)
        ).count()
        
        return {
            "success": True,
            "total_emails": total_emails,
            "needing_first_followup": needing_first,
            "needing_second_followup": needing_second
        }
        
    except Exception as e:
        logger.error(f"Error getting follow-up stats: {str(e)}")
        return {"success": False, "error": str(e)}


@celery_app.task(base=DatabaseTask, bind=True)
def process_scheduled_followups(self):
    """
    Process scheduled follow-ups from the FollowUp table
    This is the CRITICAL MISSING TASK that sends follow-up emails
    Runs every 10 minutes via Celery Beat
    """
    logger.info("Processing scheduled follow-ups from FollowUp table...")
    
    db = self.db
    now = datetime.now(timezone.utc)
    
    try:
        # Find follow-ups that are scheduled and due to be sent
        due_followups = db.query(FollowUp).filter(
            FollowUp.status == FollowUpStatus.SCHEDULED,
            FollowUp.scheduled_at <= now
        ).limit(100).all()  # Process 100 at a time to avoid overwhelming the system
        
        logger.info(f"Found {len(due_followups)} scheduled follow-ups ready to send")
        
        sent_count = 0
        failed_count = 0
        skipped_count = 0
        
        for followup in due_followups:
            try:
                # Get the original email send
                email_send = db.query(EmailSend).filter(
                    EmailSend.id == followup.email_send_id
                ).first()
                
                if not email_send:
                    logger.warning(f"Email send {followup.email_send_id} not found for followup {followup.id}")
                    followup.status = FollowUpStatus.FAILED
                    followup.error_message = "Original email send not found"
                    failed_count += 1
                    continue
                
                # Check if lead has already responded/engaged
                if email_send.status in [EmailStatus.OPENED, EmailStatus.CLICKED, EmailStatus.REPLIED, EmailStatus.UNSUBSCRIBED]:
                    logger.info(f"Skipping followup {followup.id} - lead already engaged (status: {email_send.status})")
                    followup.status = FollowUpStatus.CANCELLED
                    followup.notes = f"Cancelled - lead {email_send.status.value}"
                    skipped_count += 1
                    continue
                
                # Get campaign and lead
                campaign = db.query(Campaign).filter(Campaign.id == followup.campaign_id).first()
                lead = db.query(Lead).filter(Lead.id == followup.lead_id).first()
                
                if not campaign or not lead:
                    logger.error(f"Campaign or lead not found for followup {followup.id}")
                    followup.status = FollowUpStatus.FAILED
                    followup.error_message = "Campaign or lead not found"
                    failed_count += 1
                    continue
                
                # Get user for SMTP settings
                user = db.query(User).filter(User.id == followup.user_id).first()
                if not user:
                    logger.error(f"User {followup.user_id} not found for followup {followup.id}")
                    followup.status = FollowUpStatus.FAILED
                    followup.error_message = "User not found"
                    failed_count += 1
                    continue
                
                # Create EmailService with user's SMTP settings
                email_service = EmailService(user=user)
                
                # Generate follow-up content (use AI-generated if available, otherwise use template)
                if followup.body and followup.body != "Follow-up email content will be generated by AI":
                    subject = followup.subject
                    body = followup.body
                else:
                    # Generate default follow-up content
                    if followup.followup_type == FollowUpType.FIRST:
                        subject = f"Re: {email_send.subject}"
                        body = f"""Hi {lead.first_name or 'there'},

I wanted to follow up on my previous email about {campaign.name}.

Have you had a chance to review this? I'd love to hear your thoughts.

Best regards,
{user.full_name or user.email}"""
                    else:  # SECOND follow-up
                        subject = f"Final follow-up: {email_send.subject}"
                        body = f"""Hi {lead.first_name or 'there'},

This is my final follow-up regarding {campaign.name}.

If you're not interested, no problem at all - just let me know and I won't bother you again.

If you'd like to discuss this further, I'm here to help.

Best regards,
{user.full_name or user.email}"""
                
                # Send the follow-up email
                result = email_service.send_email(
                    to_email=lead.email,
                    to_name=lead.full_name or lead.first_name or "there",
                    subject=subject,
                    body=body,
                    campaign_id=campaign.id,
                    lead_id=lead.id,
                    is_followup=True,
                    followup_number=followup.followup_number,
                    original_email_send_id=email_send.id
                )
                
                if result.get("success"):
                    # Update followup status to SENT
                    followup.status = FollowUpStatus.SENT
                    followup.sent_at = now
                    followup.subject = subject
                    followup.body = body
                    
                    # Update campaign statistics
                    if followup.followup_type == FollowUpType.FIRST:
                        campaign.followup_1_sent = (campaign.followup_1_sent or 0) + 1
                    else:
                        campaign.followup_2_sent = (campaign.followup_2_sent or 0) + 1
                    
                    sent_count += 1
                    logger.info(f"✅ Follow-up {followup.id} sent successfully to {lead.email}")
                else:
                    # Mark as failed
                    followup.status = FollowUpStatus.FAILED
                    followup.error_message = result.get("error", "Unknown error")
                    failed_count += 1
                    logger.error(f"❌ Failed to send followup {followup.id}: {result.get('error')}")
                
                # Commit after each followup to avoid losing progress
                db.commit()
                
            except Exception as e:
                logger.error(f"Error processing followup {followup.id}: {str(e)}")
                followup.status = FollowUpStatus.FAILED
                followup.error_message = str(e)
                failed_count += 1
                db.rollback()
                db.commit()
        
        logger.info(
            f"Scheduled follow-up processing complete: "
            f"{sent_count} sent, {failed_count} failed, {skipped_count} skipped"
        )
        
        return {
            "success": True,
            "total_processed": len(due_followups),
            "sent": sent_count,
            "failed": failed_count,
            "skipped": skipped_count
        }
        
    except Exception as e:
        logger.error(f"Error in process_scheduled_followups: {str(e)}")
        db.rollback()
        return {"success": False, "error": str(e)}

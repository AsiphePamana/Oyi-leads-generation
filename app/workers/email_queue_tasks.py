"""
Email Queue Processing Tasks
Celery tasks for processing the email queue
"""

from typing import Dict, Any
import logging
from app.core.celery_app import celery_app
from app.core.database import SessionLocal
from app.services.enhanced_email_service import EnhancedEmailService

logger = logging.getLogger(__name__)


@celery_app.task(bind=True, max_retries=3)
def process_email_queue_task(self, max_emails: int = 50) -> Dict[str, Any]:
    """
    Process pending emails in the queue
    
    This task should run periodically to send queued emails.
    """
    db = SessionLocal()
    
    try:
        logger.info(f"📧 Processing email queue (max: {max_emails})...")
        
        # Process the queue
        stats = EnhancedEmailService.process_email_queue(db, max_emails=max_emails)
        
        logger.info(f"✅ Email queue processed: {stats}")
        
        return {
            "success": True,
            "stats": stats
        }
        
    except Exception as e:
        logger.error(f"❌ Error processing email queue: {e}")
        # Retry the task
        raise self.retry(exc=e, countdown=60)
        
    finally:
        db.close()


@celery_app.on_after_configure.connect
def setup_periodic_email_queue_processing(sender, **kwargs):
    """
    Set up periodic task to process email queue
    Runs every 30 seconds
    """
    sender.add_periodic_task(
        30.0,  # Every 30 seconds
        process_email_queue_task.s(),
        name='process-email-queue-every-30s'
    )
    
    logger.info("✅ Periodic email queue processing task registered (every 30 seconds)")

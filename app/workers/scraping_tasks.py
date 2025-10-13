from celery import current_task
from celery.schedules import crontab
from sqlalchemy.orm import Session
from typing import Dict, Any
import logging
import asyncio

from app.core.celery_app import celery_app
from app.core.database import get_db
from app.services.lead_scraping_service import lead_scraping_service
from app.models.scraping_job import ScrapingJob, ScrapingStatus, ScrapingQuota

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@celery_app.task(bind=True, max_retries=3, default_retry_delay=300)  # 5 minutes
def start_scraping_job_task(self, job_id: int) -> Dict[str, Any]:
    """Start a lead scraping job"""
    
    db = next(get_db())
    
    try:
        logger.info(f"Starting scraping job {job_id}")
        
        # Get job details
        job = db.query(ScrapingJob).filter(ScrapingJob.id == job_id).first()
        if not job:
            logger.error(f"Scraping job {job_id} not found")
            return {"success": False, "error": "Job not found"}
        
        # Check if job is still valid to run
        if job.status not in [ScrapingStatus.PENDING, ScrapingStatus.RUNNING]:
            logger.warning(f"Job {job_id} status is {job.status}, skipping")
            return {"success": False, "error": f"Job status is {job.status}"}
        
        # Update task ID for tracking
        if hasattr(current_task, 'request'):
            job.celery_task_id = current_task.request.id
            db.commit()
        
        # Start the scraping process
        result = asyncio.run(lead_scraping_service.start_scraping_job(job_id, db))
        
        if result["success"]:
            logger.info(f"Scraping job {job_id} completed successfully")
            
            # Update quota usage
            quota = db.query(ScrapingQuota).filter(
                ScrapingQuota.user_id == job.user_id,
                ScrapingQuota.organization_id == job.organization_id
            ).first()
            
            if quota:
                quota.increment_usage(
                    count=result.get("total_scraped", 0),
                    source=job.source
                )
                db.commit()
        else:
            logger.error(f"Scraping job {job_id} failed: {result.get('error')}")
            
            # Retry if possible
            if job.can_retry():
                logger.info(f"Retrying scraping job {job_id} (attempt {job.retry_count + 1})")
                raise self.retry(countdown=60 * (job.retry_count + 1))  # Exponential backoff
        
        return result
        
    except Exception as e:
        logger.error(f"Error in scraping job {job_id}: {str(e)}")
        
        # Update job status
        if job:
            job.mark_failed(str(e))
            db.commit()
        
        # Retry if possible
        try:
            if job and job.can_retry():
                logger.info(f"Retrying scraping job {job_id} due to error")
                raise self.retry(countdown=60 * (job.retry_count + 1), exc=e)
        except Exception:
            pass  # Max retries exceeded
        
        return {"success": False, "error": str(e)}
    
    finally:
        db.close()


@celery_app.task
def process_scraped_leads_task(job_id: int) -> Dict[str, Any]:
    """Process scraped leads into actual Lead records"""
    
    db = next(get_db())
    
    try:
        logger.info(f"Processing scraped leads for job {job_id}")
        
        job = db.query(ScrapingJob).filter(ScrapingJob.id == job_id).first()
        if not job:
            return {"success": False, "error": "Job not found"}
        
        # Get unprocessed scraped leads
        from app.models.scraping_job import ScrapedLead
        scraped_leads = db.query(ScrapedLead).filter(
            ScrapedLead.scraping_job_id == job_id,
            ScrapedLead.is_processed == False
        ).all()
        
        if not scraped_leads:
            return {"success": True, "message": "No leads to process"}
        
        # Process leads
        leads_created = asyncio.run(lead_scraping_service.process_scraped_leads(
            scraped_leads, job, db
        ))
        
        # Update job statistics
        job.total_processed = len(scraped_leads)
        job.total_leads_created = leads_created
        db.commit()
        
        logger.info(f"Processed {len(scraped_leads)} scraped leads, created {leads_created} new leads")
        
        return {
            "success": True,
            "total_processed": len(scraped_leads),
            "leads_created": leads_created
        }
        
    except Exception as e:
        logger.error(f"Error processing scraped leads for job {job_id}: {str(e)}")
        return {"success": False, "error": str(e)}
    
    finally:
        db.close()


@celery_app.task
def enhance_scraped_leads_with_ai_task(job_id: int) -> Dict[str, Any]:
    """Enhance scraped leads using AI"""
    
    db = next(get_db())
    
    try:
        logger.info(f"AI enhancing scraped leads for job {job_id}")
        
        job = db.query(ScrapingJob).filter(ScrapingJob.id == job_id).first()
        if not job:
            return {"success": False, "error": "Job not found"}
        
        if not job.ai_enhancement_enabled:
            return {"success": True, "message": "AI enhancement disabled for this job"}
        
        # Get unprocessed scraped leads
        from app.models.scraping_job import ScrapedLead
        scraped_leads = db.query(ScrapedLead).filter(
            ScrapedLead.scraping_job_id == job_id,
            ScrapedLead.ai_processed == False
        ).limit(50).all()  # Process in batches of 50
        
        enhanced_count = 0
        
        for scraped_lead in scraped_leads:
            try:
                asyncio.run(lead_scraping_service.enhance_lead_with_ai(scraped_lead, job.user_id))
                enhanced_count += 1
                
                # Commit every 10 records
                if enhanced_count % 10 == 0:
                    db.commit()
                    
            except Exception as e:
                logger.error(f"Error enhancing scraped lead {scraped_lead.id}: {str(e)}")
                continue
        
        db.commit()
        
        logger.info(f"Enhanced {enhanced_count} scraped leads with AI")
        
        # If there are more leads to process, schedule another task
        remaining_leads = db.query(ScrapedLead).filter(
            ScrapedLead.scraping_job_id == job_id,
            ScrapedLead.ai_processed == False
        ).count()
        
        if remaining_leads > 0:
            # Schedule next batch
            enhance_scraped_leads_with_ai_task.delay(job_id)
        
        return {
            "success": True,
            "enhanced_count": enhanced_count,
            "remaining_leads": remaining_leads
        }
        
    except Exception as e:
        logger.error(f"Error AI enhancing scraped leads for job {job_id}: {str(e)}")
        return {"success": False, "error": str(e)}
    
    finally:
        db.close()


@celery_app.task
def cleanup_old_scraping_jobs() -> Dict[str, Any]:
    """Clean up old completed scraping jobs and data"""
    
    db = next(get_db())
    
    try:
        from datetime import datetime, timedelta
        
        # Delete jobs older than 90 days
        cutoff_date = datetime.utcnow() - timedelta(days=90)
        
        old_jobs = db.query(ScrapingJob).filter(
            ScrapingJob.completed_at < cutoff_date,
            ScrapingJob.status.in_([ScrapingStatus.COMPLETED, ScrapingStatus.FAILED, ScrapingStatus.CANCELLED])
        ).all()
        
        jobs_deleted = 0
        leads_deleted = 0
        
        for job in old_jobs:
            # Delete associated scraped leads
            from app.models.scraping_job import ScrapedLead
            scraped_leads_count = db.query(ScrapedLead).filter(
                ScrapedLead.scraping_job_id == job.id
            ).count()
            
            db.query(ScrapedLead).filter(
                ScrapedLead.scraping_job_id == job.id
            ).delete()
            
            # Delete job
            db.delete(job)
            
            jobs_deleted += 1
            leads_deleted += scraped_leads_count
        
        db.commit()
        
        logger.info(f"Cleaned up {jobs_deleted} old scraping jobs and {leads_deleted} scraped leads")
        
        return {
            "success": True,
            "jobs_deleted": jobs_deleted,
            "leads_deleted": leads_deleted
        }
        
    except Exception as e:
        logger.error(f"Error cleaning up old scraping jobs: {str(e)}")
        return {"success": False, "error": str(e)}
    
    finally:
        db.close()


@celery_app.task
def reset_daily_scraping_quotas() -> Dict[str, Any]:
    """Reset daily scraping quotas"""
    
    db = next(get_db())
    
    try:
        from datetime import datetime, timedelta
        
        # Reset quotas that haven't been reset today
        today = datetime.utcnow().date()
        
        quotas = db.query(ScrapingQuota).filter(
            ScrapingQuota.daily_reset_date < today
        ).all()
        
        reset_count = 0
        
        for quota in quotas:
            quota.reset_daily_usage()
            reset_count += 1
        
        db.commit()
        
        logger.info(f"Reset daily quotas for {reset_count} users")
        
        return {
            "success": True,
            "quotas_reset": reset_count
        }
        
    except Exception as e:
        logger.error(f"Error resetting daily quotas: {str(e)}")
        return {"success": False, "error": str(e)}
    
    finally:
        db.close()


@celery_app.task
def reset_monthly_scraping_quotas() -> Dict[str, Any]:
    """Reset monthly scraping quotas"""
    
    db = next(get_db())
    
    try:
        from datetime import datetime, timedelta
        import calendar
        
        # Reset quotas that haven't been reset this month
        now = datetime.utcnow()
        first_day_of_month = now.replace(day=1).date()
        
        quotas = db.query(ScrapingQuota).filter(
            ScrapingQuota.monthly_reset_date < first_day_of_month
        ).all()
        
        reset_count = 0
        
        for quota in quotas:
            quota.reset_monthly_usage()
            reset_count += 1
        
        db.commit()
        
        logger.info(f"Reset monthly quotas for {reset_count} users")
        
        return {
            "success": True,
            "quotas_reset": reset_count
        }
        
    except Exception as e:
        logger.error(f"Error resetting monthly quotas: {str(e)}")
        return {"success": False, "error": str(e)}
    
    finally:
        db.close()


# Schedule periodic tasks
@celery_app.on_after_configure.connect
def setup_periodic_tasks(sender, **kwargs):
    """Setup periodic tasks for scraping maintenance"""
    
    # Clean up old jobs daily at 2 AM
    sender.add_periodic_task(
        crontab(hour=2, minute=0),
        cleanup_old_scraping_jobs.s(),
        name='cleanup_old_scraping_jobs'
    )
    
    # Reset daily quotas at midnight
    sender.add_periodic_task(
        crontab(hour=0, minute=0),
        reset_daily_scraping_quotas.s(),
        name='reset_daily_scraping_quotas'
    )
    
    # Reset monthly quotas on the 1st of each month
    sender.add_periodic_task(
        crontab(hour=0, minute=0, day_of_month=1),
        reset_monthly_scraping_quotas.s(),
        name='reset_monthly_scraping_quotas'
    )

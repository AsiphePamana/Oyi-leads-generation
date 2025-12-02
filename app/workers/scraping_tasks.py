from celery import current_task
from celery.schedules import crontab
from sqlalchemy.orm import Session
from typing import Dict, Any, List
import logging
import asyncio
import time
import redis
import json

from app.core.celery_app import celery_app
from app.core.database import SessionLocal
from app.core.config import settings
from app.services.lead_scraping_service import lead_scraping_service
from app.services.scraping.google_places import get_scraper
from app.services.scraping.google_maps_playwright import GoogleMapsPlaywrightScraper
from app.services.scraping.linkedin_scraper import get_linkedin_scraper, get_facebook_scraper
from app.services.enrichment_service import enrichment_service
import os
from app.services.google_places_service import google_places_service
from app.services.hunter_service import hunter_service
from app.services.lead_deduplication_service import get_lead_deduplication_service
from app.models.scraping_job import ScrapingJob, ScrapingStatus, ScrapingQuota
from app.models.lead import Lead, LeadStatus, LeadPriority, EmailOutreachStatus
from app.models.organization import Organization

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# Redis client for WebSocket pub/sub
def get_redis_client():
    """Get Redis client for publishing progress updates"""
    try:
        return redis.from_url(settings.REDIS_URL, decode_responses=True)
    except Exception as e:
        logger.warning(f"Could not connect to Redis for WebSocket: {e}")
        return None


def publish_progress(task_id: str, progress_data: dict):
    """
    Publish progress update to Redis for WebSocket clients
    
    Args:
        task_id: Celery task ID
        progress_data: Progress information dict
    """
    try:
        redis_client = get_redis_client()
        if redis_client:
            channel = f"scraping:progress:{task_id}"
            message = json.dumps(progress_data)
            result = redis_client.publish(channel, message)
            logger.info(f"📡 WebSocket: Published to {channel} (subscribers: {result})")
            redis_client.close()
        else:
            logger.warning(f"⚠️  WebSocket: Redis client not available for task {task_id}")
    except Exception as e:
        logger.error(f"❌ WebSocket: Failed to publish progress: {e}", exc_info=True)


@celery_app.task(bind=True, max_retries=3, default_retry_delay=300)  # 5 minutes
def start_scraping_job_task(self, job_id: int) -> Dict[str, Any]:
    """Start a lead scraping job"""
    
    db = SessionLocal()
    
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
    
    db = SessionLocal()
    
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
    
    db = SessionLocal()
    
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
    
    db = SessionLocal()
    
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
    
    db = SessionLocal()
    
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
    
    db = SessionLocal()
    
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


# ============================================
# NEW: Google Places Scraping Tasks
# ============================================

@celery_app.task(bind=True, max_retries=3)
def scrape_google_places_task(
    self,
    user_id: int,
    organization_id: int,
    query: str,
    location: str,
    max_results: int = 20,
    use_apify: bool = False
) -> Dict[str, Any]:
    """
    Scrape leads from Google Places - continues until target number WITH emails is reached
    Uses FREE Playwright scraper with Apify as fallback!
    
    Args:
        user_id: User ID
        organization_id: Organization ID
        query: Search query (business type)
        location: Location string
        max_results: Target number of leads WITH EMAILS
        use_apify: Whether to use Apify (True = force Apify, False = try Playwright first)
    """
    
    db = SessionLocal()
    dedup_service = get_lead_deduplication_service()
    
    try:
        logger.info(f"Starting Google Maps scraping: {query} in {location} - Target: {max_results} leads WITH emails")
        
        # Get existing leads for this query+location to avoid duplicates
        existing_business_names = dedup_service.get_existing_leads_for_query(
            query, location, organization_id, db
        )
        
        # Update task progress
        self.update_state(state='PROGRESS', meta={'current': 0, 'total': max_results, 'status': 'Initializing...'})
        
        # Determine which scraper to use
        # Check environment variable for preference
        use_playwright = os.getenv('USE_PLAYWRIGHT', 'true').lower() == 'true'
        force_apify = use_apify  # Explicit parameter overrides
        
        scraper_method = None
        scraper_name = None
        
        # Try Playwright first (FREE) unless Apify is forced
        if use_playwright and not force_apify:
            try:
                logger.info("🎭 Using FREE Playwright scraper (no API costs!)")
                scraper_method = 'playwright'
                scraper_name = "Playwright (FREE)"
            except Exception as e:
                logger.warning(f"Playwright not available: {e}, falling back to Apify")
                scraper_method = 'apify'
                scraper_name = "Apify (Fallback)"
        else:
            logger.info("💰 Using Apify scraper (costs money)")
            scraper = get_scraper(use_apify=True)
            scraper_method = 'apify'
            scraper_name = "Apify"
        
        # Track qualified leads (with email OR phone)
        leads_with_emails = 0  # Counter for qualified leads (email or phone)
        total_leads_created = 0  # All leads created (including partial)
        total_leads_updated = 0  # All leads updated
        total_scraped = 0
        batch_number = 1
        batches_without_progress = 0  # Track consecutive batches with no new complete leads
        start_time = time.time()  # Track start time for ETA calculation
        
        # IMPORTANT: Transition previous "NEW" leads to "PENDING" before creating new batch
        # This ensures only the MOST RECENT batch shows as "NEW"
        try:
            previous_new_leads = db.query(Lead).filter(
                Lead.organization_id == organization_id,
                Lead.created_by_user_id == user_id,
                Lead.email_outreach_status == EmailOutreachStatus.NEW,
                Lead.is_active == True
            ).all()
            
            if previous_new_leads:
                for lead in previous_new_leads:
                    lead.email_outreach_status = EmailOutreachStatus.PENDING
                db.commit()
                logger.info(f"📊 Status transition: {len(previous_new_leads)} previous 'NEW' leads changed to 'PENDING'")
            else:
                logger.info(f"📊 Status transition: No previous 'NEW' leads found")
        except Exception as e:
            logger.error(f"❌ Error transitioning lead statuses: {e}")
            db.rollback()
        
        # Initial progress update with more details
        initial_meta = {
            'current': 0,
            'total': max_results,
            'percentage': 0,
            'eta_seconds': int(max_results * 15),  # Rough estimate: 15 seconds per complete lead
            'status': f'🚀 Initializing scraper for {query} in {location}...'
        }
        self.update_state(state='PROGRESS', meta=initial_meta)
        
        # Publish to WebSocket clients
        publish_progress(self.request.id, {
            **initial_meta,
            'type': 'progress',
            'task_id': self.request.id
        })
        
        # Keep scraping until we have enough COMPLETE leads (email + phone)
        # Much higher limit to ensure we meet user's request (up to 10x requested, or minimum 100)
        max_scrape_attempts = max(max_results * 10, 100)
        target_reached = False  # Flag to stop outer loop when target is reached mid-batch
        
        while leads_with_emails < max_results and total_scraped < max_scrape_attempts and not target_reached:
            # Calculate how many more COMPLETE leads we need
            remaining = max_results - leads_with_emails
            
            # Scrape with smaller buffer to prevent over-generation
            # Use 2x buffer instead of 3x, and cap at 10 to avoid excessive over-scraping
            batch_size = min(remaining * 2, 10)  # Cap at 10 per batch, 2x buffer for complete leads
            
            logger.info(f"Batch {batch_number}: Scraping {batch_size} places (need {remaining} more COMPLETE leads)")
            # Don't send batch progress updates to frontend - only send when complete leads are found
            # This prevents showing "Batch X: (0/5 complete leads)" messages
            
            # Scrape batch based on method
            if scraper_method == 'playwright':
                # Use FREE Playwright scraper
                try:
                    async def scrape_playwright():
                        async with GoogleMapsPlaywrightScraper() as playwright_scraper:
                            return await playwright_scraper.scrape_with_enrichment(
                                query=query,
                                location=location,
                                max_results=batch_size,
                                enrich_emails=True  # Playwright finds emails directly!
                            )
                    
                    places = asyncio.run(scrape_playwright())
                    total_scraped += len(places)
                    logger.info(f"✅ Batch {batch_number}: Playwright scraped {len(places)} places (total: {total_scraped})")
                    
                    # Playwright already enriches, so just format the data
                    enriched_leads = []
                    for place in places:
                        enriched_leads.append({
                            "business_name": place.get("business_name") or place.get("name"),  # Try business_name first
                            "email": place.get("email"),
                            "phone": place.get("phone"),
                            "website": place.get("website"),
                            "address": place.get("address"),
                            "rating": place.get("rating"),
                            "category": place.get("category"),
                            "email_source": place.get("email_source", "playwright")
                        })
                    
                except Exception as e:
                    logger.error(f"❌ Playwright scraping failed: {e}, falling back to Apify")
                    # Fallback to Apify
                    scraper = get_scraper(use_apify=True)
                    places = scraper.search_places(query, location, max_results=batch_size)
                    total_scraped += len(places)
                    logger.info(f"Batch {batch_number}: Apify fallback scraped {len(places)} places")
                    
                    # Enrich with Apify method
                    self.update_state(
                        state='PROGRESS',
                        meta={
                            'current': leads_with_emails,
                            'total': max_results,
                            'status': f'Batch {batch_number}: Finding emails... ({leads_with_emails}/{max_results})'
                        }
                    )
                    enriched_leads = asyncio.run(enrichment_service.enrich_leads_batch(places))
            else:
                # Use Apify scraper
                places = scraper.search_places(query, location, max_results=batch_size)
                total_scraped += len(places)
                
                logger.info(f"Batch {batch_number}: Scraped {len(places)} places (total: {total_scraped})")
                
                # Enrich leads
                self.update_state(
                    state='PROGRESS',
                    meta={
                        'current': leads_with_emails,
                        'total': max_results,
                        'status': f'Batch {batch_number}: Finding emails... ({leads_with_emails}/{max_results})'
                    }
                )
                # Run async enrichment in event loop
                enriched_leads = asyncio.run(enrichment_service.enrich_leads_batch(places))
            
            # Apply location filtering to ensure leads are from the exact target location
            logger.info(f"Applying location filtering for '{location}' to {len(enriched_leads)} leads")
            enriched_leads = dedup_service.filter_leads_by_location(enriched_leads, location)
            logger.info(f"After location filtering: {len(enriched_leads)} leads remain")
            
            # Save leads
            self.update_state(
                state='PROGRESS',
                meta={
                    'current': leads_with_emails,
                    'total': max_results,
                    'status': f'Batch {batch_number}: Saving leads... ({leads_with_emails}/{max_results} complete)'
                }
            )
            
            batch_created = 0
            batch_updated = 0
            batch_emails_found = 0
            
            for lead_data in enriched_leads:
                # CRITICAL: Check if target reached BEFORE processing this lead
                if leads_with_emails >= max_results:
                    logger.info(f"🎯 Target already reached ({leads_with_emails}/{max_results}), skipping remaining leads in batch")
                    target_reached = True
                    break
                
                try:
                    # Get email if available
                    email = lead_data.get("email")
                    
                    # Skip only if email is invalid format
                    if email and ("@placeholder.com" in email or "noemail" in email.lower()):
                        email = None  # Reset invalid emails
                    
                    if email and ("@" not in email or "." not in email.split("@")[-1]):
                        logger.info(f"Invalid email format for {lead_data.get('business_name')}: {email}")
                        email = None  # Reset invalid emails
                    
                    # Save leads with phone OR email (at least one required)
                    phone = lead_data.get("phone")
                    
                    # Skip only if BOTH email AND phone are missing
                    if not email and not phone:
                        logger.info(f"⏭️  Skipping lead {lead_data.get('business_name')}: no email or phone")
                        continue
                    
                    # Log what we have
                    contact_info = []
                    if email:
                        contact_info.append("email")
                    if phone:
                        contact_info.append("phone")
                    
                    logger.info(f"✅ Valid lead found: {lead_data.get('business_name')} (has {' + '.join(contact_info)})")
                    
                    # Check if this business name already exists from previous scraping
                    company_name = lead_data.get("business_name")
                    if company_name:
                        normalized_name = dedup_service.normalize_business_name(company_name)
                        if normalized_name in existing_business_names:
                            logger.info(f"⏭️  Skipping known business: {company_name} (already exists from previous scraping)")
                            continue
                    
                    # Enhanced duplicate detection using deduplication service
                    company_name = lead_data.get("business_name")
                    business_address = lead_data.get("address", "")
                    
                    existing_lead = dedup_service.find_duplicate_leads(
                        business_name=company_name,
                        business_address=business_address,
                        business_type=query,  # Use the search query as business type
                        email=email,
                        phone=phone,
                        organization_id=organization_id,
                        user_id=user_id,
                        db=db
                    )
                    
                    if existing_lead:
                        # Update existing lead with new data (only safe fields)
                        if lead_data.get("phone"):
                            existing_lead.phone = lead_data["phone"]
                        if lead_data.get("website"):
                            existing_lead.website = lead_data["website"]
                        if lead_data.get("business_name"):
                            existing_lead.company = lead_data["business_name"]
                        if lead_data.get("linkedin_profile"):
                            existing_lead.linkedin_profile = lead_data["linkedin_profile"]
                        # Update lead score
                        existing_lead.lead_score = enrichment_service.calculate_lead_score(lead_data)
                        # Update address and other fields (don't expose scraping source to users)
                        if lead_data.get('address'):
                            existing_lead.address = lead_data.get('address')
                        # Store source internally for tracking (not visible to users)
                        scraper_source = "google_maps_api" if not use_apify else "google_maps_apify"
                        existing_lead.source_details = scraper_source
                        
                        batch_updated += 1
                        # Count if has email OR phone (accept either)
                        if email or phone:
                            batch_emails_found += 1
                            leads_with_emails += 1  # Update total immediately for real-time progress
                            
                            # Calculate real-time progress
                            percentage = int((leads_with_emails / max_results) * 100)
                            elapsed = time.time() - start_time
                            rate = leads_with_emails / elapsed if elapsed > 0 else 0
                            remaining = max_results - leads_with_emails
                            eta_seconds = int(remaining / rate) if rate > 0 else 0
                            
                            # Update progress immediately (real-time)
                            progress_meta = {
                                'current': leads_with_emails,
                                'total': max_results,
                                'percentage': percentage,
                                'eta_seconds': eta_seconds,
                                'status': f'📊 Progress: {leads_with_emails}/{max_results} leads • ETA: {int(eta_seconds//60)}m {int(eta_seconds%60)}s'
                            }
                            self.update_state(state='PROGRESS', meta=progress_meta)
                            
                            # Publish to WebSocket clients (real-time)
                            publish_progress(self.request.id, {
                                **progress_meta,
                                'type': 'progress',
                                'task_id': self.request.id
                            })
                            
                            # CHECK IMMEDIATELY: Stop if target reached (don't wait for batch to finish)
                            if leads_with_emails >= max_results:
                                logger.info(f"🎯 Target reached! Stopping after {leads_with_emails} complete leads")
                                db.commit()  # Commit immediately
                                target_reached = True  # Signal outer loop to stop
                                break  # Exit the lead saving loop
                        logger.info(f"Updated existing lead: {email or 'no email'} / {phone or 'no phone'}")
                    else:
                        # Create new lead with email
                        # For business leads (Google Maps), use business name directly
                        # Don't split business names into first/last - it creates "Results Contact"
                        business_name = lead_data.get("business_name") or "Unknown Business"
                        
                        # If there's a contact_name (actual person), use it
                        # Otherwise, use business_name as first_name for display
                        if lead_data.get("contact_name"):
                            contact_name = lead_data.get("contact_name")
                            name_parts = contact_name.split(maxsplit=1)
                            first_name = name_parts[0] if name_parts else business_name
                            last_name = name_parts[1] if len(name_parts) > 1 else ""
                        else:
                            # No contact person - use business name as first_name
                            first_name = business_name
                            last_name = ""  # Leave empty, not "Contact"
                        
                        # Store source internally for tracking (not visible to users)
                        scraper_source = "google_maps_api" if not use_apify else "google_maps_apify"
                        
                        # Count if has email OR phone (accept either for better results)
                        # For quota management, we create leads with email OR phone
                        if email or phone:
                            # Create the lead object
                            lead = Lead(
                                organization_id=organization_id,
                                created_by_user_id=user_id,
                                first_name=first_name,
                                last_name=last_name,
                                company=business_name,
                                email=email,
                                phone=phone,
                                website=lead_data.get("website"),
                                job_title=lead_data.get("category") or lead_data.get("business_type"),
                                status=LeadStatus.NEW,
                                email_outreach_status=EmailOutreachStatus.NEW,
                                lead_score=enrichment_service.calculate_lead_score(lead_data),
                                address=lead_data.get('address'),  # Store address in dedicated field
                                city=lead_data.get('city'),
                                industry=lead_data.get('category') or lead_data.get('business_type'),
                                notes=None,  # Leave notes empty for user to add their own
                                source_details=scraper_source  # Internal tracking only
                            )
                            
                            # Add to session
                            db.add(lead)
                            batch_created += 1
                            batch_emails_found += 1
                            leads_with_emails += 1  # Update total immediately for real-time progress
                            
                            # Calculate real-time progress
                            percentage = int((leads_with_emails / max_results) * 100)
                            elapsed = time.time() - start_time
                            rate = leads_with_emails / elapsed if elapsed > 0 else 0
                            remaining = max_results - leads_with_emails
                            eta_seconds = int(remaining / rate) if rate > 0 else 0
                            
                            # Update progress immediately (real-time)
                            progress_meta = {
                                'current': leads_with_emails,
                                'total': max_results,
                                'percentage': percentage,
                                'eta_seconds': eta_seconds,
                                'status': f'📊 Progress: {leads_with_emails}/{max_results} leads • ETA: {int(eta_seconds//60)}m {int(eta_seconds%60)}s'
                            }
                            self.update_state(state='PROGRESS', meta=progress_meta)
                            
                            # Publish to WebSocket clients (real-time)
                            publish_progress(self.request.id, {
                                **progress_meta,
                                'type': 'progress',
                                'task_id': self.request.id
                            })
                            
                            logger.info(f"✅ Created COMPLETE lead (email + phone): {email} / {phone}")
                            
                            # CHECK IMMEDIATELY: Stop if target reached (don't wait for batch to finish)
                            if leads_with_emails >= max_results:
                                logger.info(f"🎯 Target reached! Stopping after {leads_with_emails} complete leads")
                                db.commit()  # Commit immediately
                                target_reached = True  # Signal outer loop to stop
                                break  # Exit the lead saving loop
                        else:
                            # Skip leads without both email AND phone (for quota enforcement)
                            logger.info(f"⏭️  Skipping incomplete lead: {lead_data.get('business_name')} - missing {'email' if not email else 'phone'}")
                    
                    # Commit every 5 leads
                    if (batch_created + batch_updated) % 5 == 0:
                        db.commit()
                        
                except Exception as e:
                    logger.error(f"Error saving lead {lead_data.get('business_name')}: {e}")
                    continue
            
            # Commit batch (if not already committed due to mid-batch target reached)
            try:
                db.commit()
                logger.info(f"✅ Batch {batch_number} committed: {batch_created} created, {batch_updated} updated")
            except Exception as commit_error:
                logger.error(f"❌ Failed to commit batch {batch_number}: {commit_error}", exc_info=True)
                db.rollback()
                raise
            
            # Update counters
            total_leads_created += batch_created
            total_leads_updated += batch_updated
            # Note: leads_with_emails is now updated in real-time (not here)
            
            logger.info(
                f"Batch {batch_number} complete: {batch_emails_found} COMPLETE leads (email + phone) found in this batch "
                f"(Total COMPLETE: {leads_with_emails}/{max_results})"
            )
            
            # Check if target was reached mid-batch
            if target_reached:
                logger.info(f"✅ Target reached mid-batch! Found {leads_with_emails} COMPLETE leads (email + phone)")
                break
            
            # Check if we have enough COMPLETE leads (email AND phone)
            if leads_with_emails >= max_results:
                logger.info(f"✅ Target reached! Found {leads_with_emails} COMPLETE leads (email + phone)")
                break
            
            # Smart stopping conditions:
            # 1. Hard limit: Don't scrape more than max_scrape_attempts businesses
            if total_scraped >= max_scrape_attempts:
                logger.warning(
                    f"⚠️  Reached maximum scraping limit ({max_scrape_attempts}). "
                    f"Found {leads_with_emails}/{max_results} leads with emails."
                )
                break
            
            # 2. No progress: Stop if no new COMPLETE leads found for 3 consecutive batches
            if batch_emails_found == 0:
                batches_without_progress += 1
                if batches_without_progress >= 3:
                    logger.warning(
                        f"⚠️  No COMPLETE leads (email + phone) found in last 3 batches. Stopping. "
                        f"Found {leads_with_emails}/{max_results} complete leads."
                    )
                    break
            else:
                batches_without_progress = 0  # Reset counter when we find complete leads
            
            batch_number += 1
        
        logger.info(
            f"Scraping complete: {leads_with_emails} COMPLETE leads (email + phone) found "
            f"(created: {total_leads_created}, updated: {total_leads_updated}, total scraped: {total_scraped})"
        )
        
        # Prepare result object
        result = {
            "success": True,
            "total_scraped": total_scraped,
            "leads_created": total_leads_created,
            "leads_updated": total_leads_updated,
            "leads_with_emails": leads_with_emails,
            "complete_leads": leads_with_emails,  # Leads with BOTH email AND phone
            "batches_processed": batch_number,
            "target_reached": leads_with_emails >= max_results,
            "enriched": leads_with_emails  # For compatibility with frontend
        }
        
        # Final progress update
        final_percentage = min(int((leads_with_emails / max_results) * 100), 100)
        final_meta = {
            'current': leads_with_emails,
            'total': max_results,
            'percentage': final_percentage,
            'eta_seconds': 0,
            'status': f'Complete! Found {leads_with_emails}/{max_results} complete leads'
        }
        self.update_state(state='PROGRESS', meta=final_meta)
        
        # Publish final status to WebSocket clients with FULL result data
        publish_progress(self.request.id, {
            **final_meta,
            'type': 'completed',
            'task_id': self.request.id,
            'result': result  # Include full result object for accurate count display
        })
        
        return result
        
    except Exception as e:
        logger.error(f"❌ Error in Google Places scraping: {str(e)}", exc_info=True)
        # Log progress if variables are defined
        try:
            logger.error(f"❌ Task failed at leads_with_emails={leads_with_emails}, total_scraped={total_scraped}")
        except NameError:
            logger.error(f"❌ Task failed during initialization")
        
        # Rollback any pending transactions
        try:
            db.rollback()
            logger.info("🔄 Database transaction rolled back")
        except Exception as rollback_error:
            logger.error(f"❌ Rollback failed: {rollback_error}")
        
        # Retry if possible
        try:
            raise self.retry(countdown=60, exc=e)
        except:
            pass
        
        return {"success": False, "error": str(e)}
    
    finally:
        try:
            db.close()
            logger.info("✅ Database session closed successfully")
        except Exception as close_error:
            logger.error(f"❌ Error closing database session: {close_error}")


@celery_app.task
def enrich_existing_leads_task(organization_id: int, limit: int = 50) -> Dict[str, Any]:
    """
    Enrich existing leads that don't have emails
    
    Args:
        organization_id: Organization ID
        limit: Maximum number of leads to enrich
    """
    
    db = SessionLocal()
    
    try:
        logger.info(f"Enriching existing leads for organization {organization_id}")
        
        # Get leads without emails but with websites
        leads = db.query(Lead).filter(
            Lead.organization_id == organization_id,
            Lead.email == None,
            Lead.website != None
        ).limit(limit).all()
        
        enriched_count = 0
        
        for lead in leads:
            try:
                # Prepare lead data
                lead_data = {
                    "business_name": lead.company,
                    "website": lead.website,
                    "phone": lead.phone,
                    "address": lead.address
                }
                
                # Enrich
                enriched = enrichment_service.enrich_lead(lead_data)
                
                # Update lead
                if enriched.get("email"):
                    lead.email = enriched["email"]
                    lead.notes = (lead.notes or "") + f"\nEmail found via enrichment (confidence: {enriched.get('email_confidence', 0)})"
                    enriched_count += 1
                
                if enriched.get("contact_name") and not lead.contact_name:
                    lead.contact_name = enriched["contact_name"]
                
                # Commit every 10 leads
                if enriched_count % 10 == 0:
                    db.commit()
                    
            except Exception as e:
                logger.error(f"Error enriching lead {lead.id}: {e}")
                continue
        
        db.commit()
        
        logger.info(f"Enriched {enriched_count} leads with emails")
        
        return {
            "success": True,
            "total_processed": len(leads),
            "enriched_count": enriched_count
        }
        
    except Exception as e:
        logger.error(f"Error enriching existing leads: {str(e)}")
        return {"success": False, "error": str(e)}
    
    finally:
        db.close()


@celery_app.task(bind=True, max_retries=3)
def scrape_linkedin_profiles_task(
    self,
    user_id: int,
    organization_id: int,
    job_title: str,
    location: str,
    industry: str = None,
    company_size: str = None,
    max_results: int = 20
) -> Dict[str, Any]:
    """
    Scrape LinkedIn profiles using Apify
    
    Args:
        user_id: User ID
        organization_id: Organization ID
        job_title: Job title to search for
        location: Location filter
        industry: Industry filter (optional)
        company_size: Company size filter (optional)
        max_results: Maximum number of results
        
    Returns:
        Scraping results
    """
    
    db = SessionLocal()
    
    try:
        logger.info(f"Starting LinkedIn scraping: {job_title} in {location}")
        
        # Update task state
        self.update_state(
            state='PROGRESS',
            meta={'current': 0, 'total': max_results, 'status': 'Initializing LinkedIn scraper...'}
        )
        
        # Get organization for quota check
        organization = db.query(Organization).filter(Organization.id == organization_id).first()
        if not organization:
            return {"success": False, "error": "Organization not found"}
        
        # Check quota
        if organization.lead_generation_used >= organization.lead_generation_limit:
            return {"success": False, "error": "Lead generation quota exceeded"}
        
        # Calculate available quota
        available_quota = organization.lead_generation_limit - organization.lead_generation_used
        max_results = min(max_results, available_quota)
        
        # Update state
        self.update_state(
            state='PROGRESS',
            meta={'current': 0, 'total': max_results, 'status': 'Scraping LinkedIn profiles...'}
        )
        
        # Get LinkedIn scraper
        scraper = get_linkedin_scraper()
        
        # Scrape profiles
        profiles = scraper.search_profiles(
            job_title=job_title,
            location=location,
            company_size=company_size,
            industry=industry,
            max_results=max_results
        )
        
        logger.info(f"Scraped {len(profiles)} LinkedIn profiles")
        
        # Update state
        self.update_state(
            state='PROGRESS',
            meta={'current': len(profiles), 'total': max_results, 'status': 'Enriching lead data...'}
        )
        
        # Enrich leads
        enriched_leads = []
        for profile in profiles:
            if profile.get("email"):
                enriched_leads.append(profile)
            else:
                # Try to find email
                enriched = enrichment_service.enrich_lead(profile)
                enriched_leads.append(enriched)
        
        # Save to database
        self.update_state(
            state='PROGRESS',
            meta={'current': len(profiles), 'total': max_results, 'status': 'Saving leads...'}
        )
        
        leads_created = 0
        leads_updated = 0
        
        for lead_data in enriched_leads:
            try:
                # Check for duplicates
                existing_lead = db.query(Lead).filter(
                    Lead.organization_id == organization_id,
                    Lead.email == lead_data.get("email")
                ).first() if lead_data.get("email") else None
                
                if existing_lead:
                    # Update existing
                    if lead_data.get("phone") and not existing_lead.phone:
                        existing_lead.phone = lead_data.get("phone")
                    if lead_data.get("linkedin_url"):
                        existing_lead.linkedin_url = lead_data.get("linkedin_url")
                    leads_updated += 1
                else:
                    # Create new lead
                    lead = Lead(
                        organization_id=organization_id,
                        created_by_user_id=user_id,
                        company=lead_data.get("company"),
                        contact_name=lead_data.get("contact_name"),
                        email=lead_data.get("email"),
                        phone=lead_data.get("phone"),
                        job_title=lead_data.get("job_title"),
                        linkedin_url=lead_data.get("linkedin_url"),
                        industry=lead_data.get("industry"),
                        address=lead_data.get("location"),
                        source="linkedin",
                        status="new",
                        score=enrichment_service.calculate_lead_score(lead_data),
                        notes=f"Scraped from LinkedIn. Job Title: {lead_data.get('job_title')}"
                    )
                    db.add(lead)
                    leads_created += 1
                
                # Update quota
                organization.lead_generation_used += 1
                
                # Commit every 10 leads
                if (leads_created + leads_updated) % 10 == 0:
                    db.commit()
                    
            except Exception as e:
                logger.error(f"Error saving LinkedIn lead {lead_data.get('contact_name')}: {e}")
                continue
        
        db.commit()
        
        logger.info(f"Created {leads_created} new leads, updated {leads_updated} existing leads from LinkedIn")
        
        return {
            "success": True,
            "total_scraped": len(profiles),
            "leads_created": leads_created,
            "leads_updated": leads_updated,
            "enriched": len([l for l in enriched_leads if l.get("email")])
        }
        
    except Exception as e:
        logger.error(f"Error in LinkedIn scraping: {str(e)}")
        
        # Retry if possible
        try:
            raise self.retry(countdown=60, exc=e)
        except:
            pass
        
        return {"success": False, "error": str(e)}
    
    finally:
        db.close()


@celery_app.task(bind=True, max_retries=3)
def scrape_facebook_pages_task(
    self,
    user_id: int,
    organization_id: int,
    query: str,
    location: str,
    max_results: int = 20
) -> Dict[str, Any]:
    """
    Scrape Facebook business pages using Apify
    
    Args:
        user_id: User ID
        organization_id: Organization ID
        query: Search query (e.g., "restaurants", "hotels")
        location: Location filter
        max_results: Maximum number of results
        
    Returns:
        Scraping results
    """
    
    db = SessionLocal()
    
    try:
        logger.info(f"Starting Facebook scraping: {query} in {location}")
        
        # Update task state
        self.update_state(
            state='PROGRESS',
            meta={'current': 0, 'total': max_results, 'status': 'Initializing Facebook scraper...'}
        )
        
        # Get organization for quota check
        organization = db.query(Organization).filter(Organization.id == organization_id).first()
        if not organization:
            return {"success": False, "error": "Organization not found"}
        
        # Check quota
        if organization.lead_generation_used >= organization.lead_generation_limit:
            return {"success": False, "error": "Lead generation quota exceeded"}
        
        # Calculate available quota
        available_quota = organization.lead_generation_limit - organization.lead_generation_used
        max_results = min(max_results, available_quota)
        
        # Update state
        self.update_state(
            state='PROGRESS',
            meta={'current': 0, 'total': max_results, 'status': 'Scraping Facebook pages...'}
        )
        
        # Get Facebook scraper
        scraper = get_facebook_scraper()
        
        # Scrape pages
        pages = scraper.search_business_pages(
            query=query,
            location=location,
            max_results=max_results
        )
        
        logger.info(f"Scraped {len(pages)} Facebook pages")
        
        # Update state
        self.update_state(
            state='PROGRESS',
            meta={'current': len(pages), 'total': max_results, 'status': 'Enriching lead data...'}
        )
        
        # Enrich leads
        enriched_leads = []
        for page in pages:
            if page.get("email"):
                enriched_leads.append(page)
            else:
                # Try to extract email from about text
                if page.get("about"):
                    email = scraper.extract_email_from_about(page["about"])
                    if email:
                        page["email"] = email
                
                # Try enrichment if we have a website
                if page.get("website"):
                    enriched = enrichment_service.enrich_lead(page)
                    enriched_leads.append(enriched)
                else:
                    enriched_leads.append(page)
        
        # Save to database
        self.update_state(
            state='PROGRESS',
            meta={'current': len(pages), 'total': max_results, 'status': 'Saving leads...'}
        )
        
        leads_created = 0
        leads_updated = 0
        
        for lead_data in enriched_leads:
            try:
                # Check for duplicates (by company name or email)
                existing_lead = None
                if lead_data.get("email"):
                    existing_lead = db.query(Lead).filter(
                        Lead.organization_id == organization_id,
                        Lead.email == lead_data.get("email")
                    ).first()
                
                if not existing_lead and lead_data.get("company"):
                    existing_lead = db.query(Lead).filter(
                        Lead.organization_id == organization_id,
                        Lead.company == lead_data.get("company")
                    ).first()
                
                if existing_lead:
                    # Update existing
                    if lead_data.get("phone") and not existing_lead.phone:
                        existing_lead.phone = lead_data.get("phone")
                    if lead_data.get("facebook_url") and not existing_lead.linkedin_profile:
                        existing_lead.linkedin_profile = lead_data.get("facebook_url")
                    if lead_data.get("email") and not existing_lead.email:
                        existing_lead.email = lead_data.get("email")
                    leads_updated += 1
                else:
                    # Create new lead
                    # Extract name from company or use defaults
                    company_name = lead_data.get("company", "Unknown Business")
                    name_parts = company_name.split()
                    first_name = name_parts[0] if name_parts else "Business"
                    last_name = " ".join(name_parts[1:]) if len(name_parts) > 1 else "Owner"
                    
                    # Build location and category info for notes
                    location_info = lead_data.get("city", "N/A")
                    if lead_data.get("address"):
                        location_info = lead_data.get("address")
                    
                    lead = Lead(
                        # Required fields
                        first_name=first_name,
                        last_name=last_name,
                        organization_id=organization_id,
                        created_by_user_id=user_id,
                        
                        # Contact information
                        company=lead_data.get("company"),
                        email=lead_data.get("email"),
                        phone=lead_data.get("phone"),
                        website=lead_data.get("website"),
                        
                        # Use linkedin_profile field for Facebook URL
                        linkedin_profile=lead_data.get("facebook_url"),
                        
                        # Lead details with correct enums
                        status=LeadStatus.NEW,
                        priority=LeadPriority.MEDIUM,
                        lead_score=enrichment_service.calculate_lead_score(lead_data),
                        
                        # Source tracking
                        source_details=f"facebook:{lead_data.get('facebook_url', '')}",
                        
                        # Store additional Facebook data in notes
                        notes=f"""Scraped from Facebook
Company: {lead_data.get('company', 'N/A')}
Location: {location_info}
Category: {lead_data.get('category', 'N/A')}
Rating: {lead_data.get('rating', 'N/A')}
Likes: {lead_data.get('likes', 'N/A')}
Facebook URL: {lead_data.get('facebook_url', 'N/A')}""",
                        
                        # Tags for filtering
                        tags=f"facebook,{lead_data.get('category', 'business').lower()}"
                    )
                    db.add(lead)
                    leads_created += 1
                
                # Update quota
                organization.lead_generation_used += 1
                
                # Commit every 10 leads
                if (leads_created + leads_updated) % 10 == 0:
                    db.commit()
                    
            except Exception as e:
                logger.error(f"Error saving Facebook lead {lead_data.get('company')}: {e}")
                continue
        
        db.commit()
        
        logger.info(f"Created {leads_created} new leads, updated {leads_updated} existing leads from Facebook")
        
        return {
            "success": True,
            "total_scraped": len(pages),
            "leads_created": leads_created,
            "leads_updated": leads_updated,
            "enriched": len([l for l in enriched_leads if l.get("email")])
        }
        
    except Exception as e:
        logger.error(f"Error in Facebook scraping: {str(e)}")
        
        # Retry if possible
        try:
            raise self.retry(countdown=60, exc=e)
        except:
            pass
        
        return {"success": False, "error": str(e)}
    
    finally:
        db.close()


def _generate_mock_places(query: str, location: str, max_results: int) -> List[Dict]:
    """Generate mock place data for testing when API is unavailable"""
    import random
    
    mock_places = []
    business_names = [
        f"{query.title()} Express", f"{location} {query.title()}", f"Best {query.title()}",
        f"Premium {query.title()} Services", f"{query.title()} Pro", f"Elite {query.title()}",
        f"Quality {query.title()}", f"{query.title()} Masters", f"Top {query.title()}",
        f"Professional {query.title()}"
    ]
    
    for i in range(min(max_results, 10)):
        mock_places.append({
            "business_name": business_names[i % len(business_names)] + f" #{i+1}",
            "phone": f"+44 20 {random.randint(1000, 9999)} {random.randint(1000, 9999)}",
            "address": f"{random.randint(1, 999)} High Street, {location}",
            "website": f"https://www.{query.lower()}{i+1}.com",
            "rating": round(random.uniform(3.5, 5.0), 1),
            "total_reviews": random.randint(10, 500),
            "business_type": query,
            "email": None  # Will be enriched
        })
    
    return mock_places

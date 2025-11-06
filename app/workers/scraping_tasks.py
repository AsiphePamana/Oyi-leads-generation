from celery import current_task
from celery.schedules import crontab
from sqlalchemy.orm import Session
from typing import Dict, Any, List
import logging
import asyncio

from app.core.celery_app import celery_app
from app.core.database import get_db
from app.services.lead_scraping_service import lead_scraping_service
from app.services.scraping.google_places import get_scraper
from app.services.scraping.linkedin_scraper import get_linkedin_scraper, get_facebook_scraper
from app.services.enrichment_service import enrichment_service
from app.services.google_places_service import google_places_service
from app.services.hunter_service import hunter_service
from app.models.scraping_job import ScrapingJob, ScrapingStatus, ScrapingQuota
from app.models.lead import Lead, LeadStatus
from app.models.organization import Organization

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
    
    Args:
        user_id: User ID
        organization_id: Organization ID
        query: Search query (business type)
        location: Location string
        max_results: Target number of leads WITH EMAILS
        use_apify: Whether to use Apify (recommended for production)
    """
    
    db = next(get_db())
    
    try:
        logger.info(f"Starting Google Places scraping: {query} in {location} - Target: {max_results} leads WITH emails")
        
        # Update task progress
        self.update_state(state='PROGRESS', meta={'current': 0, 'total': max_results, 'status': 'Initializing...'})
        
        # Get scraper
        scraper = get_scraper(use_apify=use_apify)
        scraper_name = "Apify" if use_apify else "Google Places API"
        
        # Track leads with emails
        leads_with_emails = 0
        total_leads_created = 0
        total_leads_updated = 0
        total_scraped = 0
        batch_number = 1
        
        # Keep scraping until we have enough leads WITH emails
        # Maximum attempts to avoid infinite loops (scrape up to 3x the requested amount)
        max_scrape_attempts = max_results * 3
        
        while leads_with_emails < max_results and total_scraped < max_scrape_attempts:
            # Calculate how many more we need
            remaining = max_results - leads_with_emails
            
            # Scrape with buffer (ask for 2x what we need, since ~60% will have emails)
            batch_size = min(remaining * 2, 20)  # Cap at 20 per batch
            
            logger.info(f"Batch {batch_number}: Scraping {batch_size} places (need {remaining} more with emails)")
            self.update_state(
                state='PROGRESS',
                meta={
                    'current': leads_with_emails,
                    'total': max_results,
                    'status': f'Batch {batch_number}: Scraping with {scraper_name}... ({leads_with_emails}/{max_results} with emails)'
                }
            )
            
            # Scrape batch
            places = scraper.search_places(query, location, max_results=batch_size)
            total_scraped += len(places)
            
            logger.info(f"Batch {batch_number}: Scraped {len(places)} places (total: {total_scraped})")
            
            # Enrich leads
            self.update_state(
                state='PROGRESS',
                meta={
                    'current': leads_with_emails,
                    'total': max_results,
                    'status': f'Batch {batch_number}: Finding emails (Apify + Website + Hunter.io)... ({leads_with_emails}/{max_results})'
                }
            )
            # Run async enrichment in event loop
            enriched_leads = asyncio.run(enrichment_service.enrich_leads_batch(places))
            
            # Save leads
            self.update_state(
                state='PROGRESS',
                meta={
                    'current': leads_with_emails,
                    'total': max_results,
                    'status': f'Batch {batch_number}: Saving leads... ({leads_with_emails}/{max_results} with email + phone)'
                }
            )
            
            batch_created = 0
            batch_updated = 0
            batch_emails_found = 0
            
            for lead_data in enriched_leads:
                try:
                    # Get email if available
                    email = lead_data.get("email")
                    
                    # Skip only if email is invalid format
                    if email and ("@placeholder.com" in email or "noemail" in email.lower()):
                        email = None  # Reset invalid emails
                    
                    if email and ("@" not in email or "." not in email.split("@")[-1]):
                        logger.info(f"Invalid email format for {lead_data.get('business_name')}: {email}")
                        email = None  # Reset invalid emails
                    
                    # Only save leads with BOTH email AND phone number
                    phone = lead_data.get("phone")
                    
                    if not email or not phone:
                        missing = []
                        if not email:
                            missing.append("email")
                        if not phone:
                            missing.append("phone")
                        logger.info(f"Skipping lead {lead_data.get('business_name')}: missing {', '.join(missing)}")
                        continue
                    
                    logger.info(f"✅ Complete lead found: {lead_data.get('business_name')} (has email + phone)")
                    
                    # Check if lead already exists (by company name + location OR by email)
                    company_name = lead_data.get("business_name")
                    
                    existing_lead = None
                    # Try to find by email first (only if email exists)
                    if email:
                        existing_lead = db.query(Lead).filter(
                            Lead.email == email,
                            Lead.organization_id == organization_id
                        ).first()
                    
                    if not existing_lead and company_name and phone:
                        # Try to find by company name + phone
                        existing_lead = db.query(Lead).filter(
                            Lead.company == company_name,
                            Lead.phone == phone,
                            Lead.organization_id == organization_id
                        ).first()
                    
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
                        # Update notes with new scraping data
                        scraper_source = "Google Maps API" if not use_apify else "Google Maps via Apify"
                        existing_lead.notes = f"Updated from {scraper_source}.\nAddress: {lead_data.get('address')}\nRating: {lead_data.get('rating')}\nReviews: {lead_data.get('total_reviews')}"
                        
                        batch_updated += 1
                        batch_emails_found += 1
                        logger.info(f"Updated existing lead with email: {email}")
                    else:
                        # Create new lead with email
                        # Parse contact name into first/last name
                        contact_name = lead_data.get("contact_name") or lead_data.get("business_name") or "Unknown"
                        name_parts = contact_name.split(maxsplit=1)
                        first_name = name_parts[0] if name_parts else "Unknown"
                        last_name = name_parts[1] if len(name_parts) > 1 else "Contact"
                        
                        scraper_source = "Google Maps API" if not use_apify else "Google Maps via Apify"
                        
                        lead = Lead(
                            organization_id=organization_id,
                            created_by_user_id=user_id,
                            first_name=first_name,
                            last_name=last_name,
                            company=lead_data.get("business_name"),
                            email=email,
                            phone=lead_data.get("phone"),
                            website=lead_data.get("website"),
                            job_title=lead_data.get("business_type"),
                            status=LeadStatus.NEW,
                            lead_score=enrichment_service.calculate_lead_score(lead_data),
                            notes=f"Scraped from {scraper_source}.\nAddress: {lead_data.get('address')}\nRating: {lead_data.get('rating')}\nReviews: {lead_data.get('total_reviews')}",
                            source_details="google_maps_api" if not use_apify else "google_maps_apify"
                        )
                        db.add(lead)
                        batch_created += 1
                        batch_emails_found += 1
                        logger.info(f"Created new lead with email: {email}")
                    
                    # Commit every 5 leads
                    if (batch_created + batch_updated) % 5 == 0:
                        db.commit()
                        
                except Exception as e:
                    logger.error(f"Error saving lead {lead_data.get('business_name')}: {e}")
                    continue
            
            # Commit batch
            db.commit()
            
            # Update counters
            total_leads_created += batch_created
            total_leads_updated += batch_updated
            leads_with_emails += batch_emails_found
            
            logger.info(
                f"Batch {batch_number} complete: {batch_emails_found} complete leads found (email + phone) "
                f"(Total: {leads_with_emails}/{max_results})"
            )
            
            # Check if we have enough complete leads (email + phone)
            if leads_with_emails >= max_results:
                logger.info(f"✅ Target reached! Found {leads_with_emails} leads with email + phone")
                break
            
            # Check if we've hit max scraping limit
            if total_scraped >= max_scrape_attempts:
                logger.warning(
                    f"⚠️  Reached maximum scraping limit ({max_scrape_attempts}). "
                    f"Found {leads_with_emails}/{max_results} leads with emails."
                )
                break
            
            batch_number += 1
        
        logger.info(
            f"Scraping complete: {leads_with_emails} complete leads (email + phone) saved "
            f"(created: {total_leads_created}, updated: {total_leads_updated}, total scraped: {total_scraped})"
        )
        
        return {
            "success": True,
            "total_scraped": total_scraped,
            "leads_created": total_leads_created,
            "leads_updated": total_leads_updated,
            "leads_with_emails": leads_with_emails,
            "complete_leads": leads_with_emails,  # Leads with both email AND phone
            "batches_processed": batch_number,
            "target_reached": leads_with_emails >= max_results
        }
        
    except Exception as e:
        logger.error(f"Error in Google Places scraping: {str(e)}")
        
        # Retry if possible
        try:
            raise self.retry(countdown=60, exc=e)
        except:
            pass
        
        return {"success": False, "error": str(e)}
    
    finally:
        db.close()


@celery_app.task
def enrich_existing_leads_task(organization_id: int, limit: int = 50) -> Dict[str, Any]:
    """
    Enrich existing leads that don't have emails
    
    Args:
        organization_id: Organization ID
        limit: Maximum number of leads to enrich
    """
    
    db = next(get_db())
    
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
    
    db = next(get_db())
    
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
    
    db = next(get_db())
    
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
                    if lead_data.get("facebook_url"):
                        existing_lead.facebook_url = lead_data.get("facebook_url")
                    if lead_data.get("email") and not existing_lead.email:
                        existing_lead.email = lead_data.get("email")
                    leads_updated += 1
                else:
                    # Create new lead
                    lead = Lead(
                        organization_id=organization_id,
                        created_by_user_id=user_id,
                        company=lead_data.get("company"),
                        email=lead_data.get("email"),
                        phone=lead_data.get("phone"),
                        website=lead_data.get("website"),
                        address=lead_data.get("address"),
                        city=lead_data.get("city"),
                        facebook_url=lead_data.get("facebook_url"),
                        industry=lead_data.get("category"),
                        source="facebook",
                        status="new",
                        score=enrichment_service.calculate_lead_score(lead_data),
                        notes=f"Scraped from Facebook. Rating: {lead_data.get('rating')}, Likes: {lead_data.get('likes')}"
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

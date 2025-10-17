from fastapi import APIRouter, Depends, HTTPException, Query, BackgroundTasks, status
from sqlalchemy.orm import Session
from typing import List, Optional
import json

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User, UserRole
from app.models.scraping_job import ScrapingJob, ScrapedLead, ScrapingQuota, ScrapingSource, ScrapingStatus
from app.models.organization import Organization
from app.services.lead_scraping_service import lead_scraping_service
from app.workers.scraping_tasks import start_scraping_job_task

router = APIRouter()


@router.post("/jobs", status_code=status.HTTP_201_CREATED)
async def create_scraping_job(
    job_data: dict,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new lead scraping job"""
    
    # Verify organization access
    organization_id = job_data.get("organization_id")
    organization = db.query(Organization).filter(Organization.id == organization_id).first()
    if not organization:
        raise HTTPException(status_code=404, detail="Organization not found")
    
    # TODO: Add organization membership check
    
    # Check scraping quota
    quota_check = lead_scraping_service.check_scraping_quota(
        current_user.id, organization_id, db
    )
    if not quota_check["allowed"]:
        raise HTTPException(status_code=429, detail=quota_check["reason"])
    
    # Validate required fields
    required_fields = ["name", "source", "search_query"]
    for field in required_fields:
        if not job_data.get(field):
            raise HTTPException(status_code=400, detail=f"Missing required field: {field}")
    
    # Create scraping job
    scraping_job = ScrapingJob(
        name=job_data["name"],
        description=job_data.get("description", ""),
        source=ScrapingSource(job_data["source"]),
        search_query=job_data["search_query"],
        location=job_data.get("location"),
        industry=job_data.get("industry"),
        company_size_min=job_data.get("company_size_min"),
        company_size_max=job_data.get("company_size_max"),
        filters=job_data.get("filters"),
        requests_per_minute=job_data.get("requests_per_minute", 30),
        delay_between_requests=job_data.get("delay_between_requests", 2.0),
        ai_enhancement_enabled=job_data.get("ai_enhancement_enabled", True),
        ai_validation_enabled=job_data.get("ai_validation_enabled", True),
        ai_enrichment_enabled=job_data.get("ai_enrichment_enabled", True),
        user_id=current_user.id,
        organization_id=organization_id
    )
    
    db.add(scraping_job)
    db.commit()
    db.refresh(scraping_job)
    
    # Start scraping job in background
    background_tasks.add_task(start_scraping_job_task.delay, scraping_job.id)
    
    return {
        "id": scraping_job.id,
        "name": scraping_job.name,
        "source": scraping_job.source,
        "status": scraping_job.status,
        "created_at": scraping_job.created_at,
        "message": "Scraping job created and started"
    }


@router.get("/jobs")
async def get_scraping_jobs(
    organization_id: int = Query(..., description="Organization ID"),
    status: Optional[ScrapingStatus] = Query(None, description="Filter by status"),
    source: Optional[ScrapingSource] = Query(None, description="Filter by source"),
    page: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(50, ge=1, le=100, description="Items per page"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get scraping jobs with filtering and pagination"""
    
    # Base query
    query = db.query(ScrapingJob).filter(
        ScrapingJob.organization_id == organization_id
    )
    
    # Apply filters
    if status:
        query = query.filter(ScrapingJob.status == status)
    
    if source:
        query = query.filter(ScrapingJob.source == source)
    
    # Order by creation date (newest first)
    query = query.order_by(ScrapingJob.created_at.desc())
    
    # Get total count
    total = query.count()
    
    # Apply pagination
    offset = (page - 1) * per_page
    jobs = query.offset(offset).limit(per_page).all()
    
    # Calculate pagination info
    pages = (total + per_page - 1) // per_page
    
    return {
        "jobs": [
            {
                "id": job.id,
                "name": job.name,
                "description": job.description,
                "source": job.source,
                "status": job.status,
                "search_query": job.search_query,
                "location": job.location,
                "industry": job.industry,
                "total_found": job.total_found,
                "total_scraped": job.total_scraped,
                "total_processed": job.total_processed,
                "total_leads_created": job.total_leads_created,
                "progress_percentage": job.progress_percentage,
                "ai_enhancement_enabled": job.ai_enhancement_enabled,
                "created_at": job.created_at,
                "started_at": job.started_at,
                "completed_at": job.completed_at,
                "error_message": job.error_message
            }
            for job in jobs
        ],
        "total": total,
        "page": page,
        "per_page": per_page,
        "pages": pages
    }


@router.get("/jobs/{job_id}")
async def get_scraping_job(
    job_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get a specific scraping job"""
    
    job = db.query(ScrapingJob).filter(ScrapingJob.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Scraping job not found")
    
    # TODO: Add organization membership check
    
    return {
        "id": job.id,
        "name": job.name,
        "description": job.description,
        "source": job.source,
        "status": job.status,
        "search_query": job.search_query,
        "location": job.location,
        "industry": job.industry,
        "company_size_min": job.company_size_min,
        "company_size_max": job.company_size_max,
        "filters": job.filters,
        "total_found": job.total_found,
        "total_scraped": job.total_scraped,
        "total_processed": job.total_processed,
        "total_leads_created": job.total_leads_created,
        "progress_percentage": job.progress_percentage,
        "current_page": job.current_page,
        "total_pages": job.total_pages,
        "error_message": job.error_message,
        "retry_count": job.retry_count,
        "max_retries": job.max_retries,
        "requests_per_minute": job.requests_per_minute,
        "delay_between_requests": job.delay_between_requests,
        "ai_enhancement_enabled": job.ai_enhancement_enabled,
        "ai_validation_enabled": job.ai_validation_enabled,
        "ai_enrichment_enabled": job.ai_enrichment_enabled,
        "created_at": job.created_at,
        "started_at": job.started_at,
        "completed_at": job.completed_at,
        "user_id": job.user_id,
        "organization_id": job.organization_id
    }


@router.post("/jobs/{job_id}/actions")
async def scraping_job_action(
    job_id: int,
    action_data: dict,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Perform actions on a scraping job (pause, resume, cancel, retry)"""
    
    job = db.query(ScrapingJob).filter(ScrapingJob.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Scraping job not found")
    
    # TODO: Add organization membership check
    
    action = action_data.get("action", "").lower()
    
    if action == "pause":
        if job.status != ScrapingStatus.RUNNING:
            raise HTTPException(
                status_code=400,
                detail=f"Cannot pause job with status: {job.status}"
            )
        
        job.status = ScrapingStatus.PAUSED
        db.commit()
        
        return {"message": "Job paused", "status": "paused"}
    
    elif action == "resume":
        if job.status != ScrapingStatus.PAUSED:
            raise HTTPException(
                status_code=400,
                detail=f"Cannot resume job with status: {job.status}"
            )
        
        job.status = ScrapingStatus.RUNNING
        db.commit()
        
        # Restart job in background
        background_tasks.add_task(start_scraping_job_task.delay, job_id)
        
        return {"message": "Job resumed", "status": "running"}
    
    elif action == "cancel":
        if job.status in [ScrapingStatus.COMPLETED, ScrapingStatus.CANCELLED]:
            raise HTTPException(
                status_code=400,
                detail=f"Cannot cancel job with status: {job.status}"
            )
        
        job.status = ScrapingStatus.CANCELLED
        db.commit()
        
        return {"message": "Job cancelled", "status": "cancelled"}
    
    elif action == "retry":
        if not job.can_retry():
            raise HTTPException(
                status_code=400,
                detail="Job cannot be retried (max retries exceeded or not failed)"
            )
        
        job.status = ScrapingStatus.PENDING
        job.retry_count += 1
        job.error_message = None
        db.commit()
        
        # Restart job in background
        background_tasks.add_task(start_scraping_job_task.delay, job_id)
        
        return {"message": "Job retry started", "status": "pending"}
    
    else:
        raise HTTPException(status_code=400, detail="Invalid action")


@router.delete("/jobs/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_scraping_job(
    job_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete a scraping job"""
    
    job = db.query(ScrapingJob).filter(ScrapingJob.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Scraping job not found")
    
    # TODO: Add organization membership check
    
    # Cannot delete running jobs
    if job.status == ScrapingStatus.RUNNING:
        raise HTTPException(
            status_code=400,
            detail="Cannot delete a running job. Cancel it first."
        )
    
    # Delete associated scraped leads
    db.query(ScrapedLead).filter(ScrapedLead.scraping_job_id == job_id).delete()
    
    db.delete(job)
    db.commit()


@router.get("/jobs/{job_id}/scraped-leads")
async def get_scraped_leads(
    job_id: int,
    processed: Optional[bool] = Query(None, description="Filter by processed status"),
    duplicate: Optional[bool] = Query(None, description="Filter by duplicate status"),
    page: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(50, ge=1, le=100, description="Items per page"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get scraped leads for a job"""
    
    # Verify job exists
    job = db.query(ScrapingJob).filter(ScrapingJob.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Scraping job not found")
    
    # Base query
    query = db.query(ScrapedLead).filter(ScrapedLead.scraping_job_id == job_id)
    
    # Apply filters
    if processed is not None:
        query = query.filter(ScrapedLead.is_processed == processed)
    
    if duplicate is not None:
        query = query.filter(ScrapedLead.is_duplicate == duplicate)
    
    # Order by scraping date (newest first)
    query = query.order_by(ScrapedLead.scraped_at.desc())
    
    # Get total count
    total = query.count()
    
    # Apply pagination
    offset = (page - 1) * per_page
    scraped_leads = query.offset(offset).limit(per_page).all()
    
    # Calculate pagination info
    pages = (total + per_page - 1) // per_page
    
    return {
        "scraped_leads": [
            {
                "id": lead.id,
                "company_name": lead.company_name,
                "contact_name": lead.contact_name,
                "email": lead.email,
                "phone": lead.phone,
                "website": lead.website,
                "address": lead.address,
                "city": lead.city,
                "industry": lead.industry,
                "linkedin_url": lead.linkedin_url,
                "facebook_url": lead.facebook_url,
                "source_url": lead.source_url,
                "scraping_source": lead.scraping_source,
                "ai_processed": lead.ai_processed,
                "ai_validation_score": lead.ai_validation_score,
                "ai_quality_score": lead.ai_quality_score,
                "is_processed": lead.is_processed,
                "is_duplicate": lead.is_duplicate,
                "data_completeness": lead.data_completeness,
                "confidence_score": lead.confidence_score,
                "scraped_at": lead.scraped_at,
                "processed_at": lead.processed_at,
                "lead_id": lead.lead_id,
                "duplicate_of_lead_id": lead.duplicate_of_lead_id
            }
            for lead in scraped_leads
        ],
        "total": total,
        "page": page,
        "per_page": per_page,
        "pages": pages
    }


@router.get("/quotas/organization/{organization_id}")
async def get_scraping_quota(
    organization_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get scraping quota for organization"""
    
    # TODO: Add organization membership check
    
    quota = db.query(ScrapingQuota).filter(
        ScrapingQuota.user_id == current_user.id,
        ScrapingQuota.organization_id == organization_id
    ).first()
    
    if not quota:
        # Create default quota
        quota = ScrapingQuota(
            user_id=current_user.id,
            organization_id=organization_id
        )
        db.add(quota)
        db.commit()
        db.refresh(quota)
    
    return {
        "monthly_limit": quota.monthly_scraping_limit,
        "monthly_usage": quota.monthly_usage,
        "monthly_remaining": quota.monthly_scraping_limit - quota.monthly_usage,
        "daily_limit": quota.daily_scraping_limit,
        "daily_usage": quota.daily_usage,
        "daily_remaining": quota.daily_scraping_limit - quota.daily_usage,
        "google_maps_limit": quota.google_maps_limit,
        "google_maps_usage": quota.google_maps_usage,
        "linkedin_limit": quota.linkedin_limit,
        "linkedin_usage": quota.linkedin_usage,
        "facebook_limit": quota.facebook_limit,
        "facebook_usage": quota.facebook_usage,
        "can_scrape": quota.can_scrape(),
        "monthly_reset_date": quota.monthly_reset_date,
        "daily_reset_date": quota.daily_reset_date
    }


@router.get("/sources")
async def get_scraping_sources():
    """Get available scraping sources"""
    
    return {
        "sources": [
            {
                "value": "google_maps",
                "label": "Google Maps Scraping",
                "description": "Scrape business listings from Google Maps",
                "requires_api_key": True,
                "supported_fields": ["name", "address", "phone", "website", "rating", "category"]
            },
            {
                "value": "linkedin",
                "label": "LinkedIn Scraping",
                "description": "Scrape professional profiles and company pages",
                "requires_api_key": True,
                "supported_fields": ["name", "company", "title", "location", "industry", "profile_url"]
            },
            {
                "value": "facebook",
                "label": "Facebook Scraping",
                "description": "Scrape business pages and profiles",
                "requires_api_key": True,
                "supported_fields": ["name", "company", "location", "website", "page_url"]
            },
            {
                "value": "yellow_pages",
                "label": "Yellow Pages",
                "description": "Scrape business directory listings",
                "requires_api_key": False,
                "supported_fields": ["name", "address", "phone", "website", "category"]
            },
            {
                "value": "yelp",
                "label": "Yelp",
                "description": "Scrape business reviews and listings",
                "requires_api_key": False,
                "supported_fields": ["name", "address", "phone", "website", "rating", "reviews"]
            }
        ]
    }


@router.post("/test-source")
async def test_scraping_source(
    test_data: dict,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Test a scraping source with sample query"""
    
    # Only admins can test scraping sources
    if current_user.role not in [UserRole.ADMIN, UserRole.SUPER_ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions to test scraping sources"
        )
    
    source = test_data.get("source")
    query = test_data.get("query", "test business")
    location = test_data.get("location", "New York, NY")
    
    if not source:
        raise HTTPException(status_code=400, detail="Source is required")
    
    try:
        # Create a test scraping job
        test_job = ScrapingJob(
            name="Test Job",
            source=ScrapingSource(source),
            search_query=query,
            location=location,
            user_id=current_user.id,
            organization_id=1,  # Use default org for testing
            requests_per_minute=10,  # Lower rate for testing
            delay_between_requests=3.0
        )
        
        # Test the scraping (limit to 5 results)
        if source == "google_maps":
            results = await lead_scraping_service.scrape_google_maps(test_job, db)
        elif source == "linkedin":
            results = await lead_scraping_service.scrape_linkedin(test_job, db)
        elif source == "facebook":
            results = await lead_scraping_service.scrape_facebook(test_job, db)
        else:
            raise HTTPException(status_code=400, detail=f"Unsupported source: {source}")
        
        return {
            "success": results.get("success", False),
            "source": source,
            "query": query,
            "location": location,
            "results_found": results.get("total_scraped", 0),
            "message": results.get("error") if not results.get("success") else "Test completed successfully"
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": f"Test failed: {str(e)}"
        }

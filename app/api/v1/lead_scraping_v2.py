"""
Lead Scraping API v2
Enhanced lead scraping with Google Places and enrichment
"""

from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks, WebSocket, WebSocketDisconnect, Response
from sqlalchemy.orm import Session
from typing import Optional
from pydantic import BaseModel
import json
import asyncio

from app.core.database import get_db
from app.core.security import get_current_user_with_refresh, get_current_user
from app.models.user import User
from app.models.organization import Organization
from app.models.lead import Lead
from app.models.scraping_job import ScrapingJob, ScrapingStatus
from app.services.quota_service import QuotaService, QuotaExceededError
from sqlalchemy import func
from datetime import datetime, timedelta
from app.core.config import settings
import redis.asyncio as aioredis
from app.workers.scraping_tasks import (
    scrape_google_places_task, 
    enrich_existing_leads_task,
    scrape_linkedin_profiles_task,
    scrape_facebook_pages_task
)
from app.core.celery_app import celery_app

router = APIRouter()


class GooglePlacesScrapingRequest(BaseModel):
    """Google Places scraping request"""
    business_type: str  # e.g., "restaurant", "hotel", "dentist"
    location: str  # e.g., "New York, NY", "Los Angeles, CA"
    max_results: int = 20
    use_apify: bool = False  # Changed to False - use FREE Playwright by default!


class LinkedInScrapingRequest(BaseModel):
    """LinkedIn scraping request"""
    job_title: str  # e.g., "Marketing Manager", "CEO"
    location: str  # e.g., "San Francisco, CA"
    industry: Optional[str] = None  # e.g., "Technology", "Healthcare"
    company_size: Optional[str] = None  # e.g., "1-10", "11-50", "51-200"
    max_results: int = 20


class FacebookScrapingRequest(BaseModel):
    """Facebook scraping request"""
    query: str  # e.g., "restaurants", "hotels", "coffee shops"
    location: str  # e.g., "Miami, FL"
    max_results: int = 20


class ScrapingStatusResponse(BaseModel):
    """Scraping task status"""
    task_id: str
    status: str
    current: Optional[int] = None
    total: Optional[int] = None
    message: Optional[str] = None
    result: Optional[dict] = None


@router.post("/scraping/google-places")
async def start_google_places_scraping(
    request: GooglePlacesScrapingRequest,
    response: Response,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_with_refresh)
):
    """
    Start Google Places scraping task
    
    Args:
        request: Scraping parameters
        
    Returns:
        Task ID for tracking progress
    """
    
    # Get user's organization via user_organizations relationship
    if not current_user.user_organizations or len(current_user.user_organizations) == 0:
        raise HTTPException(
            status_code=400,
            detail="User must belong to an organization to scrape leads"
        )
    
    user_org = current_user.user_organizations[0]
    organization = user_org.organization
    
    if not organization:
        raise HTTPException(
            status_code=400,
            detail="Organization not found"
        )
    
    # Check if user has access to Google Maps scraping
    quota_service = QuotaService(db)
    if not quota_service.check_feature_access(current_user, "google_maps"):
        raise HTTPException(
            status_code=403,
            detail={
                "message": "Google Maps scraping is not available in your current plan.",
                "feature": "google_maps",
                "upgrade_required": True,
                "action": "Upgrade your plan to access Google Maps scraping"
            }
        )
    
    # Calculate current usage by counting leads created this month
    now = datetime.utcnow()
    start_of_month = datetime(now.year, now.month, 1)
    leads_this_month = db.query(func.count(Lead.id)).filter(
        Lead.organization_id == organization.id,
        Lead.created_at >= start_of_month
    ).scalar() or 0
    
    # Check quota
    if leads_this_month >= organization.lead_generation_limit:
        raise HTTPException(
            status_code=403,
            detail=f"Lead generation quota exceeded. Used: {leads_this_month}/{organization.lead_generation_limit}"
        )
    
    # Calculate available quota
    available_quota = organization.lead_generation_limit - leads_this_month
    max_results = min(request.max_results, available_quota)
    
    if max_results <= 0:
        raise HTTPException(
            status_code=403,
            detail="No quota available for lead generation"
        )
    
    # Start scraping task
    task = scrape_google_places_task.delay(
        user_id=current_user.id,
        organization_id=organization.id,
        query=request.business_type,
        location=request.location,
        max_results=max_results,
        use_apify=request.use_apify
    )
    
    return {
        "success": True,
        "message": "Scraping task started",
        "task_id": task.id,
        "max_results": max_results,
        "available_quota": available_quota,
        "status_url": f"/api/v1/scraping/status/{task.id}",
        "websocket_url": f"/api/v1/scraping/ws/{task.id}"
    }


@router.get("/scraping/status/{task_id}")
async def get_scraping_status(
    task_id: str
):
    """
    Get scraping task status (public endpoint - no auth required)
    
    Args:
        task_id: Celery task ID (UUID - secure by design)
        
    Returns:
        Task status and progress
        
    Note:
        This endpoint is public to prevent token expiration issues during long-running scrapes.
        Task IDs are UUIDs, making them nearly impossible to guess.
    """
    
    try:
        task = celery_app.AsyncResult(task_id)
        
        if task.state == 'PENDING':
            response = {
                "task_id": task_id,
                "status": "pending",
                "message": "Task is waiting to start..."
            }
        elif task.state == 'PROGRESS':
            response = {
                "task_id": task_id,
                "status": "in_progress",
                "current": task.info.get('current', 0) if task.info else 0,
                "total": task.info.get('total', 0) if task.info else 0,
                "percentage": task.info.get('percentage', 0) if task.info else 0,
                "eta_seconds": task.info.get('eta_seconds', 0) if task.info else 0,
                "message": task.info.get('status', 'Processing...') if task.info else 'Processing...'
            }
        elif task.state == 'SUCCESS':
            response = {
                "task_id": task_id,
                "status": "completed",
                "message": "Scraping completed successfully",
                "result": task.result
            }
        elif task.state == 'FAILURE':
            response = {
                "task_id": task_id,
                "status": "failed",
                "message": str(task.info) if task.info else "Task failed"
            }
        else:
            response = {
                "task_id": task_id,
                "status": task.state.lower() if task.state else "unknown",
                "message": f"Task state: {task.state}" if task.state else "Unknown task state"
            }
        
        return response
    
    except Exception as e:
        # Log the error and return a proper response instead of 500
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Error getting task status for {task_id}: {str(e)}")
        
        raise HTTPException(
            status_code=500,
            detail=f"Error retrieving task status: {str(e)}"
        )


@router.post("/scraping/enrich-existing")
async def enrich_existing_leads(
    response: Response,
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_with_refresh)
):
    """
    Enrich existing leads that don't have emails
    
    Args:
        limit: Maximum number of leads to enrich
        
    Returns:
        Task ID for tracking progress
    """
    
    # Get user's organization via user_organizations relationship
    if not current_user.user_organizations or len(current_user.user_organizations) == 0:
        raise HTTPException(
            status_code=400,
            detail="User must belong to an organization"
        )
    
    user_org = current_user.user_organizations[0]
    organization = user_org.organization
    
    if not organization:
        raise HTTPException(
            status_code=400,
            detail="Organization not found"
        )
    
    # Start enrichment task
    task = enrich_existing_leads_task.delay(
        organization_id=organization.id,
        limit=limit
    )
    
    return {
        "success": True,
        "message": "Enrichment task started",
        "task_id": task.id,
        "status_url": f"/api/v1/scraping/status/{task.id}",
        "websocket_url": f"/api/v1/scraping/ws/{task.id}"
    }


@router.get("/scraping/quota")
async def get_scraping_quota(
    response: Response,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_with_refresh)
):
    """
    Get user's lead generation quota
    
    Returns:
        Quota information
    """
    
    # Get user's organization via user_organizations relationship
    if not current_user.user_organizations or len(current_user.user_organizations) == 0:
        return {
            "quota_limit": 0,
            "quota_used": 0,
            "quota_remaining": 0,
            "message": "No organization found"
        }
    
    user_org = current_user.user_organizations[0]
    organization = user_org.organization
    
    if not organization:
        return {
            "quota_limit": 0,
            "quota_used": 0,
            "quota_remaining": 0,
            "message": "Organization not found"
        }
    
    # Calculate current usage by counting leads created this month
    now = datetime.utcnow()
    start_of_month = datetime(now.year, now.month, 1)
    leads_this_month = db.query(func.count(Lead.id)).filter(
        Lead.organization_id == organization.id,
        Lead.created_at >= start_of_month
    ).scalar() or 0
    
    return {
        "quota_limit": organization.lead_generation_limit,
        "quota_used": leads_this_month,
        "quota_remaining": organization.lead_generation_limit - leads_this_month,
        "package": organization.package.display_name if organization.package else "Free Trial"
    }


@router.delete("/scraping/cancel/{task_id}")
async def cancel_scraping_task(
    task_id: str,
    current_user: User = Depends(get_current_user)
):
    """
    Cancel a running scraping task
    
    Args:
        task_id: Celery task ID
        
    Returns:
        Cancellation status
    """
    
    task = celery_app.AsyncResult(task_id)
    
    if task.state in ['PENDING', 'PROGRESS']:
        task.revoke(terminate=True)
        return {
            "success": True,
            "message": "Task cancelled successfully"
        }
    else:
        return {
            "success": False,
            "message": f"Cannot cancel task with status: {task.state}"
        }


@router.post("/scraping/linkedin-profiles")
async def start_linkedin_scraping(
    request: LinkedInScrapingRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Start LinkedIn profiles scraping task
    
    Args:
        request: LinkedIn scraping parameters
        
    Returns:
        Task ID for tracking progress
    """
    
    # Get user's organization via user_organizations relationship
    if not current_user.user_organizations or len(current_user.user_organizations) == 0:
        raise HTTPException(
            status_code=400,
            detail="User must belong to an organization to scrape leads"
        )
    
    user_org = current_user.user_organizations[0]
    organization = user_org.organization
    
    if not organization:
        raise HTTPException(
            status_code=400,
            detail="Organization not found"
        )
    
    # Calculate current usage by counting leads created this month
    now = datetime.utcnow()
    start_of_month = datetime(now.year, now.month, 1)
    leads_this_month = db.query(func.count(Lead.id)).filter(
        Lead.organization_id == organization.id,
        Lead.created_at >= start_of_month
    ).scalar() or 0
    
    # Check quota
    if leads_this_month >= organization.lead_generation_limit:
        raise HTTPException(
            status_code=403,
            detail=f"Lead generation quota exceeded. Used: {leads_this_month}/{organization.lead_generation_limit}"
        )
    
    # Calculate available quota
    available_quota = organization.lead_generation_limit - leads_this_month
    max_results = min(request.max_results, available_quota)
    
    if max_results <= 0:
        raise HTTPException(
            status_code=403,
            detail="No quota available for lead generation"
        )
    
    # Start scraping task
    task = scrape_linkedin_profiles_task.delay(
        user_id=current_user.id,
        organization_id=organization.id,
        job_title=request.job_title,
        location=request.location,
        industry=request.industry,
        company_size=request.company_size,
        max_results=max_results
    )
    
    return {
        "success": True,
        "message": "LinkedIn scraping task started",
        "task_id": task.id,
        "max_results": max_results,
        "available_quota": available_quota,
        "status_url": f"/api/v1/scraping/status/{task.id}",
        "websocket_url": f"/api/v1/scraping/ws/{task.id}"
    }


@router.post("/scraping/facebook-pages")
async def start_facebook_scraping(
    request: FacebookScrapingRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Start Facebook pages scraping task
    
    Args:
        request: Facebook scraping parameters
        
    Returns:
        Task ID for tracking progress
    """
    
    # Get user's organization via user_organizations relationship
    if not current_user.user_organizations or len(current_user.user_organizations) == 0:
        raise HTTPException(
            status_code=400,
            detail="User must belong to an organization to scrape leads"
        )
    
    user_org = current_user.user_organizations[0]
    organization = user_org.organization
    
    if not organization:
        raise HTTPException(
            status_code=400,
            detail="Organization not found"
        )
    
    # Calculate current usage by counting leads created this month
    now = datetime.utcnow()
    start_of_month = datetime(now.year, now.month, 1)
    leads_this_month = db.query(func.count(Lead.id)).filter(
        Lead.organization_id == organization.id,
        Lead.created_at >= start_of_month
    ).scalar() or 0
    
    # Check quota
    if leads_this_month >= organization.lead_generation_limit:
        raise HTTPException(
            status_code=403,
            detail=f"Lead generation quota exceeded. Used: {leads_this_month}/{organization.lead_generation_limit}"
        )
    
    # Calculate available quota
    available_quota = organization.lead_generation_limit - leads_this_month
    max_results = min(request.max_results, available_quota)
    
    if max_results <= 0:
        raise HTTPException(
            status_code=403,
            detail="No quota available for lead generation"
        )
    
    # Start scraping task
    task = scrape_facebook_pages_task.delay(
        user_id=current_user.id,
        organization_id=organization.id,
        query=request.query,
        location=request.location,
        max_results=max_results
    )
    
    return {
        "success": True,
        "message": "Facebook scraping task started",
        "task_id": task.id,
        "max_results": max_results,
        "available_quota": available_quota,
        "status_url": f"/api/v1/scraping/status/{task.id}",
        "websocket_url": f"/api/v1/scraping/ws/{task.id}"
    }


@router.websocket("/scraping/ws/{task_id}")
async def websocket_scraping_status(websocket: WebSocket, task_id: str):
    """
    WebSocket endpoint for real-time scraping progress updates
    
    Args:
        task_id: Celery task ID
        
    Provides real-time updates via WebSocket connection.
    Client receives JSON messages with task progress.
    """
    await websocket.accept()
    
    # Create Redis connection for pub/sub
    redis_client = None
    pubsub = None
    
    try:
        # Connect to Redis
        redis_client = await aioredis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True
        )
        pubsub = redis_client.pubsub()
        
        # Subscribe to task-specific channel
        channel = f"scraping:progress:{task_id}"
        await pubsub.subscribe(channel)
        
        # Send initial status
        task = celery_app.AsyncResult(task_id)
        initial_status = {
            "type": "connected",
            "task_id": task_id,
            "state": task.state,
            "message": "WebSocket connected"
        }
        await websocket.send_json(initial_status)
        
        # Keepalive: Send ping every 30 seconds to prevent connection timeout
        last_ping_time = asyncio.get_event_loop().time()
        PING_INTERVAL = 30  # seconds
        
        # Listen for messages from Redis pub/sub
        async for message in pubsub.listen():
            # Send periodic keepalive ping to prevent connection timeout
            current_time = asyncio.get_event_loop().time()
            if current_time - last_ping_time >= PING_INTERVAL:
                try:
                    await websocket.send_json({
                        "type": "ping",
                        "timestamp": current_time
                    })
                    last_ping_time = current_time
                except Exception:
                    break  # Connection lost
            if message["type"] == "message":
                try:
                    # Forward progress update to WebSocket client
                    progress_data = json.loads(message["data"])
                    await websocket.send_json(progress_data)
                    
                    # If task is complete, close connection
                    if progress_data.get("status") in ["completed", "failed"]:
                        break
                        
                except json.JSONDecodeError:
                    # Invalid JSON, skip
                    continue
                except WebSocketDisconnect:
                    break
                    
    except WebSocketDisconnect:
        pass
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"WebSocket error for task {task_id}: {str(e)}")
        try:
            await websocket.send_json({
                "type": "error",
                "message": f"Connection error: {str(e)}"
            })
        except:
            pass
    finally:
        # Cleanup
        if pubsub:
            await pubsub.unsubscribe(channel)
            await pubsub.close()
        if redis_client:
            await redis_client.close()
        try:
            await websocket.close()
        except:
            pass


@router.get("/jobs/{job_id}/status")
async def get_scraping_job_status(
    job_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get the status of a scraping job
    
    This endpoint allows the frontend to poll for job status,
    providing a fallback when WebSocket connections are unreliable.
    """
    # Get the scraping job
    job = db.query(ScrapingJob).filter(
        ScrapingJob.id == job_id,
        ScrapingJob.user_id == current_user.id
    ).first()
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Scraping job not found"
        )
    
    # Calculate time elapsed
    time_elapsed = None
    if job.started_at:
        elapsed_delta = datetime.now(job.started_at.tzinfo) - job.started_at
        time_elapsed = int(elapsed_delta.total_seconds())
    
    # Estimate time remaining
    time_remaining = None
    if job.progress_percentage > 0 and time_elapsed and job.status == ScrapingStatus.RUNNING:
        estimated_total = time_elapsed / (job.progress_percentage / 100)
        time_remaining = int(estimated_total - time_elapsed)
    
    return {
        "job_id": job.id,
        "name": job.name,
        "status": job.status.value,
        "progress_percentage": job.progress_percentage,
        "current_page": job.current_page,
        "total_pages": job.total_pages,
        "total_found": job.total_found,
        "total_scraped": job.total_scraped,
        "total_leads_created": job.total_leads_created,
        "error_message": job.error_message,
        "created_at": job.created_at.isoformat() if job.created_at else None,
        "started_at": job.started_at.isoformat() if job.started_at else None,
        "completed_at": job.completed_at.isoformat() if job.completed_at else None,
        "time_elapsed": time_elapsed,
        "time_remaining": time_remaining,
        "search_query": job.search_query,
        "location": job.location,
        "source": job.source.value
    }


@router.get("/jobs/active")
async def get_active_scraping_jobs(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get all active (running or pending) scraping jobs for the current user
    
    This helps the frontend restore state after page refresh by showing
    any jobs that are still in progress.
    """
    active_jobs = db.query(ScrapingJob).filter(
        ScrapingJob.user_id == current_user.id,
        ScrapingJob.status.in_([ScrapingStatus.PENDING, ScrapingStatus.RUNNING])
    ).order_by(ScrapingJob.created_at.desc()).all()
    
    jobs_data = []
    for job in active_jobs:
        # Calculate time elapsed
        time_elapsed = None
        if job.started_at:
            elapsed_delta = datetime.now(job.started_at.tzinfo) - job.started_at
            time_elapsed = int(elapsed_delta.total_seconds())
        
        jobs_data.append({
            "job_id": job.id,
            "name": job.name,
            "status": job.status.value,
            "progress_percentage": job.progress_percentage,
            "total_found": job.total_found,
            "total_leads_created": job.total_leads_created,
            "created_at": job.created_at.isoformat() if job.created_at else None,
            "started_at": job.started_at.isoformat() if job.started_at else None,
            "time_elapsed": time_elapsed,
            "search_query": job.search_query,
            "location": job.location,
            "source": job.source.value
        })
    
    return {
        "active_jobs": jobs_data,
        "total_active": len(jobs_data)
    }

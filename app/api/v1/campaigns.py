from fastapi import APIRouter, Depends, HTTPException, Query, status, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional
import json
from datetime import datetime, timezone
import logging

from app.core.database import get_db

# Initialize logger
logger = logging.getLogger(__name__)
from app.core.security import get_current_user
from app.models.user import User
from app.models.campaign import Campaign, CampaignStatus, CampaignType
from app.models.email_template import EmailTemplate
from app.models.lead import Lead
from app.models.organization import Organization
from app.schemas.campaign import (
    CampaignCreate, CampaignUpdate, CampaignResponse,
    CampaignList, CampaignStats, CampaignPreview, CampaignAction
)
from app.services.rate_limit_service import rate_limit_service
from app.services.quota_service import QuotaService, QuotaExceededError
from app.workers.campaign_tasks import start_campaign, pause_campaign, resume_campaign, cancel_campaign

router = APIRouter()


@router.post("/", response_model=CampaignResponse, status_code=status.HTTP_201_CREATED)
async def create_campaign(
    campaign_data: CampaignCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new email campaign"""
    
    # Check campaign quota before creating
    quota_service = QuotaService(db)
    try:
        quota_service.check_campaign_quota(current_user, campaign_data.organization_id)
    except QuotaExceededError as e:
        # Log quota exceeded error
        logger.error(
            f"CAMPAIGN QUOTA EXCEEDED - User {current_user.email} (Org {campaign_data.organization_id}): "
            f"Current campaigns: {e.current}/{e.limit}"
        )
        
        raise HTTPException(
            status_code=403,
            detail={
                "error_code": "CAMPAIGN_QUOTA_EXCEEDED",
                "message": e.message,
                "quota_type": e.quota_type,
                "current_usage": e.current,
                "quota_limit": e.limit,
                "remaining": max(0, e.limit - e.current),
                "upgrade_required": True,
                "action_required": "Please upgrade your package to create more campaigns."
            }
        )
    
    # Verify organization access
    organization = db.query(Organization).filter(Organization.id == campaign_data.organization_id).first()
    if not organization:
        raise HTTPException(status_code=404, detail="Organization not found")
    
    # Verify email template exists and belongs to organization (if provided)
    template = None
    if campaign_data.email_template_id:
        template = db.query(EmailTemplate).filter(
            EmailTemplate.id == campaign_data.email_template_id,
            EmailTemplate.organization_id == campaign_data.organization_id
        ).first()
        
        if not template:
            raise HTTPException(status_code=404, detail="Email template not found or doesn't belong to organization")
    
    # Check if campaign name already exists in organization
    existing_campaign = db.query(Campaign).filter(
        Campaign.name == campaign_data.name,
        Campaign.organization_id == campaign_data.organization_id
    ).first()
    
    if existing_campaign:
        raise HTTPException(
            status_code=400,
            detail="Campaign with this name already exists in the organization"
        )
    
    # Validate target leads or filters
    target_leads_count = 0
    leads_with_email_count = 0
    leads_without_email_count = 0
    
    if campaign_data.target_lead_ids:
        try:
            lead_ids = json.loads(campaign_data.target_lead_ids)
            
            # Count total selected leads
            target_leads_count = db.query(Lead).filter(
                Lead.id.in_(lead_ids),
                Lead.organization_id == campaign_data.organization_id,
                Lead.is_active == True
            ).count()
            
            # Count leads WITH valid emails (these will actually receive emails)
            leads_with_email_count = db.query(Lead).filter(
                Lead.id.in_(lead_ids),
                Lead.organization_id == campaign_data.organization_id,
                Lead.is_active == True,
                Lead.email.isnot(None),
                Lead.email != ""
            ).count()
            
            leads_without_email_count = target_leads_count - leads_with_email_count
            
        except json.JSONDecodeError:
            raise HTTPException(status_code=400, detail="Invalid JSON in target_lead_ids")
    
    if target_leads_count == 0 and not campaign_data.lead_filters:
        raise HTTPException(status_code=400, detail="Campaign must have target leads or lead filters")
    
    # WARNING: If NO leads have valid emails, reject the campaign
    if leads_with_email_count == 0 and target_leads_count > 0:
        raise HTTPException(
            status_code=400, 
            detail={
                "message": f"None of the {target_leads_count} selected leads have valid email addresses. Email campaigns require leads with emails.",
                "leads_selected": target_leads_count,
                "leads_with_email": 0,
                "leads_without_email": leads_without_email_count,
                "suggestion": "Filter leads by 'Has Email' or use phone-based campaigns for leads without emails."
            }
        )
    
    # WARNING: If SOME leads don't have emails, include in response (frontend should show this)
    if leads_without_email_count > 0:
        logger.warning(
            f"Campaign {campaign_data.name}: {leads_without_email_count} of {target_leads_count} "
            f"selected leads don't have emails and will be skipped"
        )
    
    # Check email sending quota before creating campaign (use actual email count)
    try:
        quota_service.check_email_sending_quota(
            current_user, 
            campaign_data.organization_id,
            emails_to_send=leads_with_email_count  # Use actual count of leads with emails
        )
    except QuotaExceededError as e:
        # Log quota exceeded error for monitoring
        logger.error(
            f"QUOTA EXCEEDED - User {current_user.email} (Org {campaign_data.organization_id}): "
            f"Attempted to send {leads_with_email_count} emails. "
            f"Current usage: {e.current}/{e.limit}. "
            f"Remaining: {e.limit - e.current}"
        )
        
        # Return detailed error response
        raise HTTPException(
            status_code=403,
            detail={
                "error_code": "QUOTA_EXCEEDED",
                "message": e.message,
                "quota_type": e.quota_type,
                "current_usage": e.current,
                "quota_limit": e.limit,
                "remaining": max(0, e.limit - e.current),
                "emails_attempted": leads_with_email_count,
                "upgrade_required": True,
                "action_required": "Please upgrade your package to send more emails or wait for your quota to reset."
            }
        )
    
    # Check if user has SMTP settings configured (REQUIRED)
    if not (current_user.smtp_host and current_user.smtp_username and current_user.smtp_password):
        raise HTTPException(
            status_code=400,
            detail={
                "message": "SMTP configuration required. Please configure your SMTP settings before creating campaigns.",
                "error_code": "SMTP_NOT_CONFIGURED",
                "action_required": "Go to Profile Settings > Email Configuration to set up your SMTP server."
            }
        )
    
    # Check rate limits for the organization
    rate_check = rate_limit_service.check_rate_limit(f"org_{campaign_data.organization_id}")
    if not rate_check["allowed"]:
        raise HTTPException(
            status_code=429,
            detail=f"Rate limit exceeded: {rate_check['reason']}"
        )
    
    # Create campaign
    logger.info(f"Creating campaign: '{campaign_data.name}' for organization {campaign_data.organization_id}")
    logger.info(f"Campaign config: send_immediately={campaign_data.send_immediately}, batch_size={campaign_data.batch_size}")
    
    campaign = Campaign(
        name=campaign_data.name,
        description=campaign_data.description,
        campaign_type=campaign_data.campaign_type,
        email_template_id=campaign_data.email_template_id,
        subject=campaign_data.subject,
        body=campaign_data.body,
        scheduled_at=campaign_data.scheduled_at,
        target_lead_ids=campaign_data.target_lead_ids,
        lead_filters=campaign_data.lead_filters,
        send_immediately=campaign_data.send_immediately,
        batch_size=campaign_data.batch_size,
        batch_delay_minutes=campaign_data.batch_delay_minutes,
        created_by_id=current_user.id,
        organization_id=campaign_data.organization_id,
        status=CampaignStatus.DRAFT
    )
    
    db.add(campaign)
    db.commit()
    db.refresh(campaign)
    
    logger.info(f"Campaign {campaign.id} created successfully with status: {campaign.status}")
    
    # Auto-start campaign if send_immediately is True
    if campaign_data.send_immediately:
        logger.info(f"Campaign {campaign.id}: send_immediately=True, starting immediately")
        # Set status to RUNNING immediately to prevent race condition with schedule_campaigns task
        campaign.status = CampaignStatus.RUNNING
        campaign.started_at = datetime.now(timezone.utc)
        # DO NOT set scheduled_at for immediate campaigns to prevent periodic scheduler from picking it up
        db.commit()
        
        # Queue campaign start task (Celery task)
        logger.info(f"Campaign {campaign.id}: Queuing start_campaign Celery task")
        task = start_campaign.delay(campaign.id)
        logger.info(f"Campaign {campaign.id}: Celery task queued with ID: {task.id}")
    
    # Add validation summary to response
    from app.schemas.campaign import ValidationSummary
    campaign_dict = campaign.__dict__.copy()
    campaign_dict['validation_summary'] = ValidationSummary(
        total_selected=target_leads_count,
        valid_emails=leads_with_email_count,
        skipped_no_email=leads_without_email_count,
        skipped_invalid=0,  # We already filtered these out
        will_send_to=leads_with_email_count
    )
    
    return campaign


@router.get("/", response_model=CampaignList)
async def get_campaigns(
    organization_id: int = Query(..., description="Organization ID"),
    status: Optional[CampaignStatus] = Query(None, description="Filter by campaign status"),
    campaign_type: Optional[CampaignType] = Query(None, description="Filter by campaign type"),
    search: Optional[str] = Query(None, description="Search in name and description"),
    page: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(50, ge=1, le=100, description="Items per page"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get campaigns with filtering and pagination - filtered by user role"""
    from app.core.permissions import filter_by_user_access
    
    # Base query with role-based filtering
    # - SUPER_ADMIN: sees all campaigns
    # - ADMIN: sees all campaigns in their organization
    # - MEMBER: sees only their own campaigns
    query = db.query(Campaign)
    query = filter_by_user_access(query, Campaign, current_user, organization_id)
    
    # Apply filters
    if status:
        query = query.filter(Campaign.status == status)
    
    if campaign_type:
        query = query.filter(Campaign.campaign_type == campaign_type)
    
    if search:
        search_term = f"%{search}%"
        query = query.filter(
            (Campaign.name.ilike(search_term)) |
            (Campaign.description.ilike(search_term))
        )
    
    # Order by creation date (newest first)
    query = query.order_by(Campaign.created_at.desc())
    
    # Get total count
    total = query.count()
    
    # Apply pagination
    offset = (page - 1) * per_page
    campaigns = query.offset(offset).limit(per_page).all()
    
    # Calculate pagination info
    pages = (total + per_page - 1) // per_page
    
    return CampaignList(
        campaigns=campaigns,
        total=total,
        page=page,
        per_page=per_page,
        pages=pages
    )


@router.get("/quotas")
async def get_campaign_quotas(
    organization_id: int = Query(..., description="Organization ID"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get quota information for campaigns and other features"""
    quota_service = QuotaService(db)
    
    try:
        quota_summary = quota_service.get_quota_summary(current_user, organization_id)
        return quota_summary
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching quota information: {str(e)}"
        )


@router.get("/{campaign_id}", response_model=CampaignResponse)
async def get_campaign(
    campaign_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get a specific campaign"""
    
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    
    # TODO: Add organization membership check
    
    return campaign


@router.put("/{campaign_id}", response_model=CampaignResponse)
async def update_campaign(
    campaign_id: int,
    campaign_data: CampaignUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update a campaign"""
    
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    
    # TODO: Add organization membership check
    
    # Check if campaign can be updated (not running or completed)
    if campaign.status in [CampaignStatus.RUNNING, CampaignStatus.COMPLETED]:
        raise HTTPException(
            status_code=400,
            detail=f"Cannot update campaign with status: {campaign.status}"
        )
    
    # Validate email template if being updated
    if campaign_data.email_template_id:
        template = db.query(EmailTemplate).filter(
            EmailTemplate.id == campaign_data.email_template_id,
            EmailTemplate.organization_id == campaign.organization_id
        ).first()
        
        if not template:
            raise HTTPException(
                status_code=404,
                detail="Email template not found or doesn't belong to organization"
            )
    
    # Check for name conflicts if name is being updated
    if campaign_data.name and campaign_data.name != campaign.name:
        existing_campaign = db.query(Campaign).filter(
            Campaign.name == campaign_data.name,
            Campaign.organization_id == campaign.organization_id,
            Campaign.id != campaign_id
        ).first()
        
        if existing_campaign:
            raise HTTPException(
                status_code=400,
                detail="Campaign with this name already exists in the organization"
            )
    
    # Update fields
    update_data = campaign_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(campaign, field, value)
    
    db.commit()
    db.refresh(campaign)
    
    return campaign


@router.delete("/{campaign_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_campaign(
    campaign_id: int,
    force: bool = False,  # Add force parameter
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete a campaign (use force=true to delete running campaigns)"""
    
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    
    # TODO: Add organization membership check
    
    # If campaign is running and force is not set, automatically cancel it
    if campaign.status == CampaignStatus.RUNNING:
        if not force:
            # Automatically cancel the campaign before deletion
            campaign.status = CampaignStatus.CANCELLED
            db.commit()
    
    # Delete associated records in order (to avoid foreign key constraints)
    from app.models.email_send import EmailSend
    from app.models.followup import FollowUp
    from app.models.email_event import EmailEvent
    from app.models.email_response import EmailResponse
    
    try:
        # Delete follow-ups first
        db.query(FollowUp).filter(FollowUp.campaign_id == campaign_id).delete()
        
        # Delete email responses
        db.query(EmailResponse).filter(EmailResponse.campaign_id == campaign_id).delete()
        
        # Get all email_send IDs for this campaign
        email_send_ids = [es.id for es in db.query(EmailSend.id).filter(EmailSend.campaign_id == campaign_id).all()]
        
        # Delete email events for these email sends
        if email_send_ids:
            db.query(EmailEvent).filter(EmailEvent.email_send_id.in_(email_send_ids)).delete(synchronize_session=False)
        
        # Delete email sends
        db.query(EmailSend).filter(EmailSend.campaign_id == campaign_id).delete()
        
        # Finally delete the campaign
        db.delete(campaign)
        db.commit()
        
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail=f"Cannot delete campaign: {str(e)}"
        )


@router.post("/{campaign_id}/actions", response_model=dict)
async def campaign_action(
    campaign_id: int,
    action_data: CampaignAction,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Perform actions on a campaign (start, pause, resume, cancel)"""
    
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    
    # TODO: Add organization membership check
    
    action = action_data.action.lower()
    
    if action == "start":
        if campaign.status != CampaignStatus.DRAFT and campaign.status != CampaignStatus.SCHEDULED:
            raise HTTPException(
                status_code=400,
                detail=f"Cannot start campaign with status: {campaign.status}"
            )
        
        # Update status to scheduled
        campaign.status = CampaignStatus.SCHEDULED
        if campaign.send_immediately:
            campaign.scheduled_at = datetime.now(timezone.utc)
        
        db.commit()
        
        # Queue campaign start task
        background_tasks.add_task(start_campaign.delay, campaign_id)
        
        return {"message": "Campaign start queued", "status": "scheduled"}
    
    elif action == "pause":
        if campaign.status != CampaignStatus.RUNNING:
            raise HTTPException(
                status_code=400,
                detail=f"Cannot pause campaign with status: {campaign.status}"
            )
        
        # Queue pause task
        background_tasks.add_task(pause_campaign.delay, campaign_id)
        
        return {"message": "Campaign pause queued", "status": "pausing"}
    
    elif action == "resume":
        if campaign.status != CampaignStatus.PAUSED:
            raise HTTPException(
                status_code=400,
                detail=f"Cannot resume campaign with status: {campaign.status}"
            )
        
        # Queue resume task
        background_tasks.add_task(resume_campaign.delay, campaign_id)
        
        return {"message": "Campaign resume queued", "status": "resuming"}
    
    elif action == "cancel":
        if campaign.status in [CampaignStatus.COMPLETED, CampaignStatus.CANCELLED]:
            raise HTTPException(
                status_code=400,
                detail=f"Cannot cancel campaign with status: {campaign.status}"
            )
        
        # Queue cancel task
        background_tasks.add_task(cancel_campaign.delay, campaign_id)
        
        return {"message": "Campaign cancellation queued", "status": "cancelling"}
    
    else:
        raise HTTPException(status_code=400, detail="Invalid action")


@router.get("/{campaign_id}/preview", response_model=CampaignPreview)
async def preview_campaign(
    campaign_id: int,
    limit: int = Query(5, ge=1, le=20, description="Number of sample leads to include"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Preview a campaign with sample target leads"""
    
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    
    # Get email template
    template = db.query(EmailTemplate).filter(EmailTemplate.id == campaign.email_template_id).first()
    if not template:
        raise HTTPException(status_code=404, detail="Email template not found")
    
    # Get target leads using the same logic as campaign execution
    from app.workers.campaign_tasks import get_campaign_target_leads
    target_leads = get_campaign_target_leads(db, campaign)
    
    # Prepare sample leads data
    sample_leads = []
    for lead in target_leads[:limit]:
        sample_leads.append({
            "id": lead.id,
            "name": lead.full_name,
            "email": lead.email,
            "company": lead.company,
            "job_title": lead.job_title,
            "status": lead.status,
            "priority": lead.priority
        })
    
    return CampaignPreview(
        campaign_id=campaign.id,
        email_template_id=template.id,
        subject=template.subject,
        html_content=template.html_content,
        text_content=template.text_content,
        estimated_recipients=len(target_leads),
        target_leads=sample_leads
    )


@router.get("/{campaign_id}/status")
async def get_campaign_status(
    campaign_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get lightweight campaign status for real-time polling"""
    
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    
    # TODO: Add organization membership check
    
    # Calculate progress percentage
    progress_percentage = 0
    if campaign.total_recipients and campaign.total_recipients > 0:
        progress_percentage = round((campaign.emails_sent / campaign.total_recipients) * 100, 1)
    
    # Quick response for polling - no heavy calculations
    return {
        "campaign_id": campaign.id,
        "status": campaign.status.value if hasattr(campaign.status, 'value') else campaign.status,
        "total_recipients": campaign.total_recipients or 0,
        "emails_sent": campaign.emails_sent or 0,
        "emails_opened": campaign.emails_opened or 0,
        "emails_clicked": campaign.emails_clicked or 0,
        "progress_percentage": progress_percentage,
        "last_updated": datetime.now(timezone.utc).isoformat()
    }


@router.get("/{campaign_id}/stats", response_model=CampaignStats)
async def get_campaign_stats(
    campaign_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get detailed campaign statistics"""
    
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    
    # TODO: Add organization membership check
    
    # Recalculate rates to ensure they're up to date
    campaign.calculate_rates()
    db.commit()
    
    return CampaignStats(
        campaign_id=campaign.id,
        campaign_name=campaign.name,
        status=campaign.status,
        total_recipients=campaign.total_recipients,
        emails_sent=campaign.emails_sent,
        emails_delivered=campaign.emails_delivered,
        emails_opened=campaign.emails_opened,
        emails_clicked=campaign.emails_clicked,
        emails_bounced=campaign.emails_bounced,
        emails_unsubscribed=campaign.emails_unsubscribed,
        delivery_rate=campaign.delivery_rate,
        open_rate=campaign.open_rate,
        click_rate=campaign.click_rate,
        bounce_rate=campaign.bounce_rate,
        unsubscribe_rate=campaign.unsubscribe_rate,
        created_at=campaign.created_at,
        started_at=campaign.started_at,
        completed_at=campaign.completed_at
    )


@router.post("/{campaign_id}/duplicate", response_model=CampaignResponse)
async def duplicate_campaign(
    campaign_id: int,
    new_name: str = Query(..., description="Name for the duplicated campaign"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Duplicate a campaign"""
    
    original_campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
    if not original_campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    
    # Check if new name already exists
    existing_campaign = db.query(Campaign).filter(
        Campaign.name == new_name,
        Campaign.organization_id == original_campaign.organization_id
    ).first()
    
    if existing_campaign:
        raise HTTPException(
            status_code=400,
            detail="Campaign with this name already exists in the organization"
        )
    
    # Create duplicate
    duplicate_campaign = Campaign(
        name=new_name,
        description=f"Copy of {original_campaign.name}",
        campaign_type=original_campaign.campaign_type,
        email_template_id=original_campaign.email_template_id,
        target_lead_ids=original_campaign.target_lead_ids,
        lead_filters=original_campaign.lead_filters,
        send_immediately=False,  # Duplicates should not send immediately
        batch_size=original_campaign.batch_size,
        batch_delay_minutes=original_campaign.batch_delay_minutes,
        created_by_id=current_user.id,
        organization_id=original_campaign.organization_id,
        status=CampaignStatus.DRAFT
    )
    
    db.add(duplicate_campaign)
    db.commit()
    db.refresh(duplicate_campaign)
    
    return duplicate_campaign

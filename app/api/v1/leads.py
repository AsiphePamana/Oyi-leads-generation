from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.schemas.lead import (
    LeadCreate, LeadUpdate, LeadResponse, LeadListItem, 
    LeadFilters, BulkLeadUpdate, LeadStats, LeadListResponse
)
from app.services.lead_service import LeadService

router = APIRouter()

@router.post("/", response_model=LeadResponse, status_code=status.HTTP_201_CREATED)
def create_lead(
    lead_data: LeadCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Create a new lead
    
    - **first_name**: Lead's first name (required)
    - **last_name**: Lead's last name (required)
    - **email**: Lead's email address (required, unique per organization)
    - **phone**: Lead's phone number (optional)
    - **company**: Lead's company (optional)
    - **job_title**: Lead's job title (optional)
    - **status**: Lead status (default: NEW)
    - **priority**: Lead priority (default: MEDIUM)
    - **estimated_value**: Potential deal value (optional)
    - **source_id**: Lead source ID (optional)
    - **team_id**: Team assignment (optional)
    - **assigned_to_user_id**: User assignment (optional)
    """
    lead = LeadService.create_lead(db, lead_data, current_user)
    return lead

@router.get("/", response_model=LeadListResponse)
def get_leads(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Number of records to return"),
    sort_by: str = Query("created_at", description="Field to sort by"),
    sort_order: str = Query("desc", regex="^(asc|desc)$", description="Sort order"),
    
    # Filters
    status: Optional[List[str]] = Query(None, description="Filter by status"),
    priority: Optional[List[str]] = Query(None, description="Filter by priority"),
    assigned_to_user_id: Optional[int] = Query(None, description="Filter by assigned user"),
    team_id: Optional[int] = Query(None, description="Filter by team"),
    source_id: Optional[int] = Query(None, description="Filter by source"),
    is_qualified: Optional[bool] = Query(None, description="Filter by qualification status"),
    min_score: Optional[int] = Query(None, ge=0, le=100, description="Minimum lead score"),
    max_score: Optional[int] = Query(None, ge=0, le=100, description="Maximum lead score"),
    search: Optional[str] = Query(None, description="Search in name, email, company"),
    
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get leads with filtering and pagination
    
    Returns a paginated list of leads with metadata including:
    - **leads**: List of lead objects
    - **total**: Total number of leads matching filters
    - **page**: Current page number
    - **pages**: Total number of pages
    - **has_next**: Whether there are more pages
    - **has_prev**: Whether there are previous pages
    """
    
    # Build filters object
    filters = LeadFilters(
        status=status,
        priority=priority,
        assigned_to_user_id=assigned_to_user_id,
        team_id=team_id,
        source_id=source_id,
        is_qualified=is_qualified,
        min_score=min_score,
        max_score=max_score,
        search=search
    )
    
    leads, total = LeadService.get_leads(
        db, current_user, filters, skip, limit, sort_by, sort_order
    )
    
    # Calculate pagination metadata
    page = (skip // limit) + 1
    pages = (total + limit - 1) // limit
    
    return {
        "leads": leads,
        "total": total,
        "page": page,
        "pages": pages,
        "has_next": skip + limit < total,
        "has_prev": skip > 0,
        "limit": limit
    }

@router.get("/stats", response_model=LeadStats)
def get_lead_stats(
    organization_id: Optional[int] = Query(None, description="Filter by organization"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get lead statistics for dashboard
    
    Returns comprehensive lead statistics including:
    - Total leads count
    - New leads count
    - Qualified leads count
    - Hot leads count (high priority or high score)
    - Leads created this month
    - Conversion rate percentage
    - Average lead score
    - Total estimated value
    """
    return LeadService.get_lead_stats(db, current_user, organization_id)

@router.get("/{lead_id}", response_model=LeadResponse)
def get_lead(
    lead_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get a specific lead by ID
    
    Returns detailed lead information including:
    - All lead fields
    - Related source information
    - Assigned user information
    - Team information
    - Organization information
    """
    return LeadService.get_lead(db, lead_id, current_user)

@router.put("/{lead_id}", response_model=LeadResponse)
def update_lead(
    lead_id: int,
    lead_data: LeadUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Update a lead
    
    Updates the specified lead with the provided data.
    Only provided fields will be updated (partial updates supported).
    
    Automatically creates activity records for significant changes:
    - Status changes
    - Assignment changes
    - Score changes
    """
    return LeadService.update_lead(db, lead_id, lead_data, current_user)

@router.delete("/{lead_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_lead(
    lead_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Delete a lead (soft delete)
    
    Marks the lead as inactive rather than permanently deleting it.
    This preserves data integrity and allows for recovery if needed.
    """
    LeadService.delete_lead(db, lead_id, current_user)
    return None

@router.post("/bulk-update", response_model=dict)
def bulk_update_leads(
    bulk_data: BulkLeadUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Bulk update multiple leads
    
    Updates multiple leads at once with the same values.
    Useful for operations like:
    - Assigning multiple leads to a user
    - Changing status of multiple leads
    - Updating priority for multiple leads
    - Adding tags to multiple leads
    
    Returns the number of leads successfully updated.
    """
    updated_count = LeadService.bulk_update_leads(db, bulk_data, current_user)
    
    return {
        "message": f"Successfully updated {updated_count} leads",
        "updated_count": updated_count,
        "requested_count": len(bulk_data.lead_ids)
    }

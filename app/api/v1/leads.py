from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
import io
import pandas as pd
from datetime import datetime

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.schemas.lead import (
    LeadCreate, LeadUpdate, LeadResponse, LeadListItem, 
    LeadFilters, BulkLeadUpdate, LeadStats, LeadListResponse
)
from app.services.lead_service import LeadService
from app.services.quota_service import QuotaService, QuotaExceededError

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
    # Check lead generation quota before creating
    quota_service = QuotaService(db)
    try:
        quota_service.check_lead_generation_quota(current_user, lead_data.organization_id, leads_to_generate=1)
    except QuotaExceededError as e:
        raise HTTPException(
            status_code=403,
            detail={
                "message": e.message,
                "quota_type": e.quota_type,
                "current": e.current,
                "limit": e.limit,
                "upgrade_required": True
            }
        )
    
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

@router.get("/export/csv")
def export_leads_csv(
    organization_id: int = Query(..., description="Organization ID"),
    status: Optional[List[str]] = Query(None, description="Filter by status"),
    priority: Optional[List[str]] = Query(None, description="Filter by priority"),
    source_id: Optional[int] = Query(None, description="Filter by source"),
    assigned_to_user_id: Optional[int] = Query(None, description="Filter by assigned user"),
    search: Optional[str] = Query(None, description="Search query"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Export leads to CSV format
    
    Returns a CSV file with all leads matching the filters.
    """
    # Get leads using the same filters as the list endpoint
    filters = LeadFilters(
        organization_id=organization_id,
        status=status,
        priority=priority,
        source_id=source_id,
        assigned_to_user_id=assigned_to_user_id,
        search=search
    )
    
    leads, total = LeadService.get_leads(db, current_user, filters, skip=0, limit=10000)
    
    # Convert to DataFrame
    data = []
    for lead in leads:
        # Handle both dict and object
        lead_data = lead if isinstance(lead, dict) else lead.__dict__
        data.append({
            'ID': lead_data.get('id', ''),
            'First Name': lead_data.get('first_name', ''),
            'Last Name': lead_data.get('last_name', ''),
            'Email': lead_data.get('email', ''),
            'Phone': lead_data.get('phone', '') or '',
            'Company': lead_data.get('company', '') or '',
            'Job Title': lead_data.get('job_title', '') or '',
            'Status': lead_data.get('status', ''),
            'Priority': lead_data.get('priority', ''),
            'Lead Score': lead_data.get('lead_score', '') or '',
            'Estimated Value': lead_data.get('estimated_value', '') or '',
            'Website': lead_data.get('website', '') or '',
            'LinkedIn': lead_data.get('linkedin_profile', '') or '',
            'Tags': ', '.join(lead_data.get('tags', [])) if lead_data.get('tags') else '',
            'Notes': lead_data.get('notes', '') or '',
            'Created At': lead_data.get('created_at', ''),
            'Updated At': lead_data.get('updated_at', '')
        })
    
    df = pd.DataFrame(data)
    
    # Create CSV in memory
    output = io.StringIO()
    df.to_csv(output, index=False)
    output.seek(0)
    
    # Generate filename with timestamp
    filename = f"leads_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )

@router.get("/export/excel")
def export_leads_excel(
    organization_id: int = Query(..., description="Organization ID"),
    status: Optional[List[str]] = Query(None, description="Filter by status"),
    priority: Optional[List[str]] = Query(None, description="Filter by priority"),
    source_id: Optional[int] = Query(None, description="Filter by source"),
    assigned_to_user_id: Optional[int] = Query(None, description="Filter by assigned user"),
    search: Optional[str] = Query(None, description="Search query"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Export leads to Excel format
    
    Returns an Excel file (.xlsx) with all leads matching the filters.
    """
    # Get leads using the same filters as the list endpoint
    filters = LeadFilters(
        organization_id=organization_id,
        status=status,
        priority=priority,
        source_id=source_id,
        assigned_to_user_id=assigned_to_user_id,
        search=search
    )
    
    try:
        leads, total = LeadService.get_leads(db, current_user, filters, skip=0, limit=10000)
        
        # Convert to DataFrame
        data = []
        for lead in leads:
            # Handle both dict and object
            lead_data = lead if isinstance(lead, dict) else lead.__dict__
            data.append({
                'ID': str(lead_data.get('id', '')),
                'First Name': str(lead_data.get('first_name', '')),
                'Last Name': str(lead_data.get('last_name', '')),
                'Email': str(lead_data.get('email', '')),
                'Phone': str(lead_data.get('phone', '') or ''),
                'Company': str(lead_data.get('company', '') or ''),
                'Job Title': str(lead_data.get('job_title', '') or ''),
                'Status': str(lead_data.get('status', '')),
                'Priority': str(lead_data.get('priority', '')),
                'Lead Score': str(lead_data.get('lead_score', '') or ''),
                'Estimated Value': str(lead_data.get('estimated_value', '') or ''),
                'Website': str(lead_data.get('website', '') or ''),
                'LinkedIn': str(lead_data.get('linkedin_profile', '') or ''),
                'Tags': ', '.join(lead_data.get('tags', [])) if lead_data.get('tags') else '',
                'Notes': str(lead_data.get('notes', '') or ''),
                'Created At': str(lead_data.get('created_at', '')),
                'Updated At': str(lead_data.get('updated_at', ''))
            })
        
        df = pd.DataFrame(data)
        
        # Create Excel in memory
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name='Leads')
        
        output.seek(0)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Export failed: {str(e)}")
    
    # Generate filename with timestamp
    filename = f"leads_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    
    return StreamingResponse(
        output,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )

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

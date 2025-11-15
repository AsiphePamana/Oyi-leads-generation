from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
import io
import csv
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.lead import Lead
from app.models.organization import Organization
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
        # Log quota exceeded error
        import logging
        logger = logging.getLogger(__name__)
        logger.error(
            f"LEAD QUOTA EXCEEDED - User {current_user.email} (Org {lead_data.organization_id}): "
            f"Current leads: {e.current}/{e.limit}"
        )
        
        raise HTTPException(
            status_code=403,
            detail={
                "error_code": "LEAD_QUOTA_EXCEEDED",
                "message": e.message,
                "quota_type": e.quota_type,
                "current_usage": e.current,
                "quota_limit": e.limit,
                "remaining": max(0, e.limit - e.current),
                "upgrade_required": True,
                "action_required": "Please upgrade your package to add more leads."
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
    email_outreach_status: Optional[List[str]] = Query(None, description="Filter by email outreach status"),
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
        email_outreach_status=email_outreach_status,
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
    organization_id: Optional[int] = Query(None, description="Organization ID"),
    lead_ids: Optional[str] = Query(None, description="Comma-separated lead IDs to export (if provided, only these leads will be exported)"),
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
    
    If lead_ids is provided, exports only those specific leads.
    Otherwise, exports all leads matching the filters.
    """
    
    try:
        # If specific lead IDs are provided, export only those
        if lead_ids:
            lead_id_list = [int(id.strip()) for id in lead_ids.split(',') if id.strip()]
            from app.models.associations import UserOrganization
            # Query with explicit join conditions to avoid ambiguity
            leads = db.query(Lead).join(
                Organization, Lead.organization_id == Organization.id
            ).join(
                UserOrganization, Organization.id == UserOrganization.organization_id
            ).filter(
                Lead.id.in_(lead_id_list),
                UserOrganization.user_id == current_user.id,
                UserOrganization.is_active == True,
                Lead.is_active == True
            ).all()
            total = len(leads)
        else:
            # Export all leads matching filters
            filters = LeadFilters(
                organization_id=organization_id,
                status=status,
                priority=priority,
                source_id=source_id,
                assigned_to_user_id=assigned_to_user_id,
                search=search
            )
            leads, total = LeadService.get_leads(db, current_user, filters, skip=0, limit=10000)
        
        # Create CSV in memory using csv module (no pandas - memory efficient)
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Write header
        writer.writerow([
            'ID', 'First Name', 'Last Name', 'Email', 'Phone', 'Company', 
            'Job Title', 'Status', 'Priority', 'Lead Score', 'Estimated Value',
            'Website', 'LinkedIn', 'Tags', 'Notes', 'Created At', 'Updated At'
        ])
        
        # Write data row by row (streaming - very memory efficient)
        for lead in leads:
            lead_data = lead if isinstance(lead, dict) else lead.__dict__
            writer.writerow([
                str(lead_data.get('id', '')),
                str(lead_data.get('first_name', '')),
                str(lead_data.get('last_name', '')),
                str(lead_data.get('email', '')),
                str(lead_data.get('phone', '') or ''),
                str(lead_data.get('company', '') or ''),
                str(lead_data.get('job_title', '') or ''),
                str(lead_data.get('status', '')),
                str(lead_data.get('priority', '')),
                str(lead_data.get('lead_score', '') or ''),
                str(lead_data.get('estimated_value', '') or ''),
                str(lead_data.get('website', '') or ''),
                str(lead_data.get('linkedin_profile', '') or ''),
                ', '.join(lead_data.get('tags', [])) if lead_data.get('tags') else '',
                str(lead_data.get('notes', '') or ''),
                str(lead_data.get('created_at', '')),
                str(lead_data.get('updated_at', ''))
            ])
        output.seek(0)
        
        # Generate filename with timestamp
        filename = f"leads_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        return StreamingResponse(
            iter([output.getvalue()]),
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename={filename}"}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Export failed: {str(e)}")

@router.get("/export/excel")
def export_leads_excel(
    organization_id: Optional[int] = Query(None, description="Organization ID"),
    lead_ids: Optional[str] = Query(None, description="Comma-separated lead IDs to export (if provided, only these leads will be exported)"),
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
    
    If lead_ids is provided, exports only those specific leads.
    Otherwise, exports all leads matching the filters.
    """
    
    try:
        # If specific lead IDs are provided, export only those
        if lead_ids:
            lead_id_list = [int(id.strip()) for id in lead_ids.split(',') if id.strip()]
            from app.models.associations import UserOrganization
            # Query with explicit join conditions to avoid ambiguity
            leads = db.query(Lead).join(
                Organization, Lead.organization_id == Organization.id
            ).join(
                UserOrganization, Organization.id == UserOrganization.organization_id
            ).filter(
                Lead.id.in_(lead_id_list),
                UserOrganization.user_id == current_user.id,
                UserOrganization.is_active == True,
                Lead.is_active == True
            ).all()
            total = len(leads)
        else:
            # Export all leads matching filters
            filters = LeadFilters(
                organization_id=organization_id,
                status=status,
                priority=priority,
                source_id=source_id,
                assigned_to_user_id=assigned_to_user_id,
                search=search
            )
            leads, total = LeadService.get_leads(db, current_user, filters, skip=0, limit=10000)
        
        # Create Excel file using openpyxl directly (no pandas - memory efficient)
        wb = Workbook()
        ws = wb.active
        ws.title = "Leads"
        
        # Define headers with styling
        headers = [
            'ID', 'First Name', 'Last Name', 'Email', 'Phone', 'Company',
            'Job Title', 'Status', 'Priority', 'Lead Score', 'Estimated Value',
            'Website', 'LinkedIn', 'Tags', 'Notes', 'Created At', 'Updated At'
        ]
        
        # Add header row with formatting
        ws.append(headers)
        for cell in ws[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(start_color="4F81BD", end_color="4F81BD", fill_type="solid")
        
        # Write data row by row (streaming - very memory efficient)
        for lead in leads:
            lead_data = lead if isinstance(lead, dict) else lead.__dict__
            ws.append([
                str(lead_data.get('id', '')),
                str(lead_data.get('first_name', '')),
                str(lead_data.get('last_name', '')),
                str(lead_data.get('email', '')),
                str(lead_data.get('phone', '') or ''),
                str(lead_data.get('company', '') or ''),
                str(lead_data.get('job_title', '') or ''),
                str(lead_data.get('status', '')),
                str(lead_data.get('priority', '')),
                str(lead_data.get('lead_score', '') or ''),
                str(lead_data.get('estimated_value', '') or ''),
                str(lead_data.get('website', '') or ''),
                str(lead_data.get('linkedin_profile', '') or ''),
                ', '.join(lead_data.get('tags', [])) if lead_data.get('tags') else '',
                str(lead_data.get('notes', '') or ''),
                str(lead_data.get('created_at', '')),
                str(lead_data.get('updated_at', ''))
            ])
        
        # Auto-adjust column widths
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)  # Cap at 50 for very long content
            ws.column_dimensions[column_letter].width = adjusted_width
        
        # Save to BytesIO
        output = io.BytesIO()
        wb.save(output)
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

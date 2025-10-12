from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.schemas.lead_source import (
    LeadSourceCreate, LeadSourceUpdate, LeadSourceResponse, LeadSourceStats
)
from app.services.lead_source_service import LeadSourceService

router = APIRouter()

@router.post("/", response_model=LeadSourceResponse, status_code=status.HTTP_201_CREATED)
def create_lead_source(
    source_data: LeadSourceCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Create a new lead source
    
    - **name**: Source name (required, unique per organization)
    - **type**: Source type (required)
    - **description**: Source description (optional)
    - **tracking_code**: UTM or tracking code (optional, unique per organization)
    - **cost_per_lead**: Cost per lead in cents (optional)
    - **monthly_cost**: Monthly cost in cents (optional)
    - **organization_id**: Organization ID (required)
    """
    return LeadSourceService.create_lead_source(db, source_data, current_user)

@router.get("/", response_model=List[LeadSourceResponse])
def get_lead_sources(
    organization_id: Optional[int] = Query(None, description="Filter by organization"),
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Number of records to return"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get lead sources with filtering
    
    Returns a list of lead sources that the user has access to.
    Can be filtered by organization and active status.
    """
    return LeadSourceService.get_lead_sources(
        db, current_user, organization_id, is_active, skip, limit
    )

@router.get("/stats", response_model=List[LeadSourceStats])
def get_lead_source_stats(
    organization_id: Optional[int] = Query(None, description="Filter by organization"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get lead source statistics
    
    Returns performance statistics for each lead source including:
    - Total leads generated
    - Qualified leads count
    - Conversion percentage
    - Cost metrics (if available)
    - ROI calculations (if cost data is available)
    """
    return LeadSourceService.get_lead_source_stats(db, current_user, organization_id)

@router.get("/{source_id}", response_model=LeadSourceResponse)
def get_lead_source(
    source_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get a specific lead source by ID
    
    Returns detailed information about the lead source including
    all configuration and performance metrics.
    """
    return LeadSourceService.get_lead_source(db, source_id, current_user)

@router.put("/{source_id}", response_model=LeadSourceResponse)
def update_lead_source(
    source_id: int,
    source_data: LeadSourceUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Update a lead source
    
    Updates the specified lead source with the provided data.
    Only provided fields will be updated (partial updates supported).
    
    Name and tracking code must remain unique within the organization.
    """
    return LeadSourceService.update_lead_source(db, source_id, source_data, current_user)

@router.delete("/{source_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_lead_source(
    source_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Delete a lead source
    
    If the source has active leads associated with it, it will be soft deleted
    (marked as inactive). If no active leads are using it, it will be permanently deleted.
    """
    LeadSourceService.delete_lead_source(db, source_id, current_user)
    return None

@router.post("/{source_id}/update-stats", response_model=dict)
def update_source_statistics(
    source_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Update cached statistics for a lead source
    
    Recalculates and updates the cached statistics for the specified lead source.
    This includes total leads, qualified leads, and conversion rates.
    
    This endpoint is useful for refreshing statistics after bulk operations
    or when you suspect the cached values are out of sync.
    """
    # Verify user has access to this source
    LeadSourceService.get_lead_source(db, source_id, current_user)
    
    # Update statistics
    LeadSourceService.update_source_statistics(db, source_id)
    
    return {"message": "Statistics updated successfully"}

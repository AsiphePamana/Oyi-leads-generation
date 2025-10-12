from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, joinedload

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.lead_note import LeadNote, LeadActivity, NoteType, ActivityType
from app.models.lead import Lead
from app.models.organization import Organization
from app.schemas.lead_note import (
    LeadNoteCreate, LeadNoteUpdate, LeadNoteResponse,
    LeadActivityCreate, LeadActivityResponse, ActivitySummary
)
from app.services.lead_service import LeadService

router = APIRouter()

# Lead Notes Endpoints

@router.post("/", response_model=LeadNoteResponse, status_code=status.HTTP_201_CREATED)
def create_lead_note(
    note_data: LeadNoteCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Create a new lead note
    
    - **lead_id**: Lead ID (required)
    - **title**: Note title (optional)
    - **content**: Note content (required)
    - **note_type**: Type of note (default: GENERAL)
    - **contact_method**: How contact was made (optional)
    - **contact_duration**: Duration in minutes (optional)
    - **requires_follow_up**: Whether follow-up is needed (default: false)
    - **follow_up_date**: When to follow up (optional)
    - **is_private**: Private note visible only to creator (default: false)
    - **is_important**: Mark as important (default: false)
    """
    
    # Verify user has access to the lead
    lead = LeadService.get_lead(db, note_data.lead_id, current_user)
    
    # Create the note
    note = LeadNote(
        **note_data.model_dump(),
        created_by_user_id=current_user.id
    )
    
    db.add(note)
    db.flush()
    
    # Create corresponding activity
    activity = LeadActivity(
        lead_id=lead.id,
        activity_type=ActivityType.NOTE_ADDED,
        title=f"Note Added: {note.note_type.value.title()}",
        description=note.title or note.content[:100] + "..." if len(note.content) > 100 else note.content,
        is_system_generated=False,
        created_by_user_id=current_user.id
    )
    db.add(activity)
    
    db.commit()
    db.refresh(note)
    return note

@router.get("/lead/{lead_id}", response_model=List[LeadNoteResponse])
def get_lead_notes(
    lead_id: int,
    note_type: Optional[NoteType] = Query(None, description="Filter by note type"),
    is_important: Optional[bool] = Query(None, description="Filter by importance"),
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(50, ge=1, le=200, description="Number of records to return"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get notes for a specific lead
    
    Returns notes for the specified lead, with optional filtering.
    Private notes are only visible to their creators.
    """
    
    # Verify user has access to the lead
    LeadService.get_lead(db, lead_id, current_user)
    
    # Build query
    query = db.query(LeadNote).options(
        joinedload(LeadNote.created_by)
    ).filter(LeadNote.lead_id == lead_id)
    
    # Filter private notes
    query = query.filter(
        (LeadNote.is_private == False) | 
        (LeadNote.created_by_user_id == current_user.id)
    )
    
    # Apply filters
    if note_type:
        query = query.filter(LeadNote.note_type == note_type)
    
    if is_important is not None:
        query = query.filter(LeadNote.is_important == is_important)
    
    # Order by creation date (newest first) and apply pagination
    notes = query.order_by(LeadNote.created_at.desc()).offset(skip).limit(limit).all()
    
    return notes

@router.get("/{note_id}", response_model=LeadNoteResponse)
def get_lead_note(
    note_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get a specific lead note by ID
    """
    
    note = db.query(LeadNote).options(
        joinedload(LeadNote.created_by),
        joinedload(LeadNote.lead)
    ).filter(LeadNote.id == note_id).first()
    
    if not note:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Note not found"
        )
    
    # Check if user has access to the lead
    LeadService.get_lead(db, note.lead_id, current_user)
    
    # Check if user can view this note (not private or created by user)
    if note.is_private and note.created_by_user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have access to this private note"
        )
    
    return note

@router.put("/{note_id}", response_model=LeadNoteResponse)
def update_lead_note(
    note_id: int,
    note_data: LeadNoteUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Update a lead note
    
    Only the creator of the note can update it.
    """
    
    note = db.query(LeadNote).filter(LeadNote.id == note_id).first()
    
    if not note:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Note not found"
        )
    
    # Check if user has access to the lead
    LeadService.get_lead(db, note.lead_id, current_user)
    
    # Only creator can update the note
    if note.created_by_user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only update notes you created"
        )
    
    # Update the note
    update_data = note_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(note, field, value)
    
    db.commit()
    db.refresh(note)
    return note

@router.delete("/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_lead_note(
    note_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Delete a lead note
    
    Only the creator of the note can delete it.
    """
    
    note = db.query(LeadNote).filter(LeadNote.id == note_id).first()
    
    if not note:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Note not found"
        )
    
    # Check if user has access to the lead
    LeadService.get_lead(db, note.lead_id, current_user)
    
    # Only creator can delete the note
    if note.created_by_user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only delete notes you created"
        )
    
    db.delete(note)
    db.commit()
    return None

# Lead Activities Endpoints

@router.post("/activities", response_model=LeadActivityResponse, status_code=status.HTTP_201_CREATED)
def create_lead_activity(
    activity_data: LeadActivityCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Create a new lead activity
    
    Manual activity creation for tracking custom interactions.
    """
    
    # Verify user has access to the lead
    LeadService.get_lead(db, activity_data.lead_id, current_user)
    
    # Create the activity
    activity = LeadActivity(
        **activity_data.model_dump(),
        created_by_user_id=current_user.id
    )
    
    db.add(activity)
    db.commit()
    db.refresh(activity)
    return activity

@router.get("/activities/lead/{lead_id}", response_model=List[LeadActivityResponse])
def get_lead_activities(
    lead_id: int,
    activity_type: Optional[ActivityType] = Query(None, description="Filter by activity type"),
    is_system_generated: Optional[bool] = Query(None, description="Filter by system vs manual activities"),
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(50, ge=1, le=200, description="Number of records to return"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get activities for a specific lead
    
    Returns the activity timeline for the specified lead.
    """
    
    # Verify user has access to the lead
    LeadService.get_lead(db, lead_id, current_user)
    
    # Build query
    query = db.query(LeadActivity).options(
        joinedload(LeadActivity.created_by)
    ).filter(LeadActivity.lead_id == lead_id)
    
    # Apply filters
    if activity_type:
        query = query.filter(LeadActivity.activity_type == activity_type)
    
    if is_system_generated is not None:
        query = query.filter(LeadActivity.is_system_generated == is_system_generated)
    
    # Order by creation date (newest first) and apply pagination
    activities = query.order_by(LeadActivity.created_at.desc()).offset(skip).limit(limit).all()
    
    return activities

@router.get("/activities/summary", response_model=ActivitySummary)
def get_activity_summary(
    organization_id: Optional[int] = Query(None, description="Filter by organization"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get activity summary for dashboard
    
    Returns summary statistics about recent activities.
    """
    
    # Base query for activities from user's organizations
    base_query = db.query(LeadActivity).join(Lead).join(Organization).join(Organization.user_organizations).filter(
        Organization.user_organizations.any(user_id=current_user.id)
    )
    
    if organization_id:
        base_query = base_query.filter(Lead.organization_id == organization_id)
    
    # Calculate statistics
    from datetime import datetime, timezone, timedelta
    
    today = datetime.now(timezone.utc).date()
    today_start = datetime.combine(today, datetime.min.time()).replace(tzinfo=timezone.utc)
    
    total_activities = base_query.count()
    activities_today = base_query.filter(LeadActivity.created_at >= today_start).count()
    
    calls_made = base_query.filter(LeadActivity.activity_type == ActivityType.CALL_MADE).count()
    emails_sent = base_query.filter(LeadActivity.activity_type == ActivityType.EMAIL_SENT).count()
    meetings_scheduled = base_query.filter(LeadActivity.activity_type == ActivityType.MEETING_SCHEDULED).count()
    
    # Get recent activities (last 10)
    recent_activities = base_query.options(
        joinedload(LeadActivity.created_by)
    ).order_by(LeadActivity.created_at.desc()).limit(10).all()
    
    return ActivitySummary(
        total_activities=total_activities,
        activities_today=activities_today,
        calls_made=calls_made,
        emails_sent=emails_sent,
        meetings_scheduled=meetings_scheduled,
        recent_activities=recent_activities
    )

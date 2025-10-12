from pydantic import BaseModel, ConfigDict, Field
from typing import Optional
from datetime import datetime
from app.models.lead_note import NoteType, ActivityType

class LeadNoteBase(BaseModel):
    title: Optional[str] = Field(None, max_length=200)
    content: str = Field(..., min_length=1)
    note_type: NoteType = NoteType.GENERAL
    contact_method: Optional[str] = Field(None, max_length=50)
    contact_duration: Optional[int] = Field(None, ge=0)  # Minutes
    requires_follow_up: bool = False
    follow_up_date: Optional[datetime] = None
    is_private: bool = False
    is_important: bool = False

class LeadNoteCreate(LeadNoteBase):
    lead_id: int

class LeadNoteUpdate(BaseModel):
    title: Optional[str] = Field(None, max_length=200)
    content: Optional[str] = Field(None, min_length=1)
    note_type: Optional[NoteType] = None
    contact_method: Optional[str] = Field(None, max_length=50)
    contact_duration: Optional[int] = Field(None, ge=0)
    requires_follow_up: Optional[bool] = None
    follow_up_date: Optional[datetime] = None
    follow_up_completed: Optional[bool] = None
    is_private: Optional[bool] = None
    is_important: Optional[bool] = None

class LeadNoteResponse(LeadNoteBase):
    id: int
    lead_id: int
    follow_up_completed: bool
    created_at: datetime
    updated_at: datetime
    created_by_user_id: int
    
    # Related data
    created_by_name: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)

class LeadActivityBase(BaseModel):
    activity_type: ActivityType
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    old_value: Optional[str] = Field(None, max_length=200)
    new_value: Optional[str] = Field(None, max_length=200)
    extra_data: Optional[str] = None  # JSON string
    is_system_generated: bool = False

class LeadActivityCreate(LeadActivityBase):
    lead_id: int

class LeadActivityResponse(LeadActivityBase):
    id: int
    lead_id: int
    created_at: datetime
    created_by_user_id: Optional[int] = None
    
    # Related data
    created_by_name: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)

class ActivitySummary(BaseModel):
    """Summary of recent activities for dashboard"""
    total_activities: int = 0
    activities_today: int = 0
    calls_made: int = 0
    emails_sent: int = 0
    meetings_scheduled: int = 0
    recent_activities: list[LeadActivityResponse] = []

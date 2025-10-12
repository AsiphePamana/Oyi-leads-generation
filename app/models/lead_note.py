from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base
import enum

class NoteType(str, enum.Enum):
    GENERAL = "general"
    CALL = "call"
    EMAIL = "email"
    MEETING = "meeting"
    FOLLOW_UP = "follow_up"
    QUALIFICATION = "qualification"
    PROPOSAL = "proposal"
    OBJECTION = "objection"
    DECISION_MAKER = "decision_maker"
    BUDGET = "budget"
    TIMELINE = "timeline"
    COMPETITOR = "competitor"
    PAIN_POINT = "pain_point"
    SOLUTION_FIT = "solution_fit"

class LeadNote(Base):
    __tablename__ = "lead_notes"

    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id"), nullable=False, index=True)
    
    # Note Content
    title = Column(String(200), nullable=True)
    content = Column(Text, nullable=False)
    note_type = Column(Enum(NoteType), default=NoteType.GENERAL, nullable=False)
    
    # Contact Information
    contact_method = Column(String(50), nullable=True)  # phone, email, in-person, video call
    contact_duration = Column(Integer, nullable=True)  # Duration in minutes
    
    # Follow-up Planning
    requires_follow_up = Column(Boolean, default=False, nullable=False)
    follow_up_date = Column(DateTime(timezone=True), nullable=True)
    follow_up_completed = Column(Boolean, default=False, nullable=False)
    
    # Visibility and Privacy
    is_private = Column(Boolean, default=False, nullable=False)  # Only visible to creator
    is_important = Column(Boolean, default=False, nullable=False)  # Flagged as important
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    created_by_user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Relationships
    lead = relationship("Lead", back_populates="notes_history")
    created_by = relationship("User", back_populates="lead_notes")
    
    def __repr__(self):
        return f"<LeadNote(id={self.id}, lead_id={self.lead_id}, type='{self.note_type}')>"

class ActivityType(str, enum.Enum):
    CREATED = "created"
    STATUS_CHANGED = "status_changed"
    ASSIGNED = "assigned"
    CONTACTED = "contacted"
    EMAIL_SENT = "email_sent"
    EMAIL_OPENED = "email_opened"
    EMAIL_CLICKED = "email_clicked"
    CALL_MADE = "call_made"
    MEETING_SCHEDULED = "meeting_scheduled"
    MEETING_COMPLETED = "meeting_completed"
    PROPOSAL_SENT = "proposal_sent"
    QUALIFIED = "qualified"
    UNQUALIFIED = "unqualified"
    WON = "won"
    LOST = "lost"
    NOTE_ADDED = "note_added"
    SCORE_UPDATED = "score_updated"

class LeadActivity(Base):
    __tablename__ = "lead_activities"

    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id"), nullable=False, index=True)
    
    # Activity Details
    activity_type = Column(Enum(ActivityType), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    
    # Activity Data (JSON-like fields)
    old_value = Column(String(200), nullable=True)  # For tracking changes
    new_value = Column(String(200), nullable=True)  # For tracking changes
    extra_data = Column(Text, nullable=True)  # JSON string for additional data
    
    # Visibility
    is_system_generated = Column(Boolean, default=False, nullable=False)
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    created_by_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)  # Null for system activities
    
    # Relationships
    lead = relationship("Lead", back_populates="activities")
    created_by = relationship("User", back_populates="lead_activities")
    
    def __repr__(self):
        return f"<LeadActivity(id={self.id}, lead_id={self.lead_id}, type='{self.activity_type}')>"

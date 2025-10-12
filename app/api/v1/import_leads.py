from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, status, BackgroundTasks
from sqlalchemy.orm import Session
import uuid
import json
from datetime import datetime

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.lead import Lead
from app.models.lead_source import LeadSource
from app.models.organization import Organization
from app.services.file_parser_service import FileParserService
from app.services.lead_service import LeadService

router = APIRouter()

# In-memory storage for import sessions (in production, use Redis or database)
import_sessions = {}

class ImportSession:
    def __init__(self, session_id: str, user_id: int, organization_id: int):
        self.session_id = session_id
        self.user_id = user_id
        self.organization_id = organization_id
        self.status = "parsing"  # parsing, ready, importing, completed, failed
        self.created_at = datetime.utcnow()
        self.total_records = 0
        self.valid_records = []
        self.invalid_records = []
        self.imported_count = 0
        self.failed_count = 0
        self.field_mapping = {}
        self.file_info = {}
        self.errors = []

@router.post("/parse", response_model=dict)
async def parse_import_file(
    file: UploadFile = File(...),
    organization_id: int = Form(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Parse uploaded file (CSV, Excel, PDF) and return preview of data
    
    This endpoint:
    1. Validates file format
    2. Parses the file content
    3. Maps fields to lead model
    4. Validates data
    5. Returns preview for user confirmation
    """
    
    # Verify user has access to organization
    from app.models.associations import UserOrganization
    user_org = db.query(Organization).join(UserOrganization).filter(
        Organization.id == organization_id,
        UserOrganization.user_id == current_user.id
    ).first()
    
    if not user_org:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have access to this organization"
        )
    
    # Validate file size (10MB limit)
    if file.size and file.size > 10 * 1024 * 1024:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="File size too large. Maximum size is 10MB."
        )
    
    try:
        # Parse the file
        parse_result = FileParserService.parse_file(file)
        
        # Create import session
        session_id = str(uuid.uuid4())
        session = ImportSession(session_id, current_user.id, organization_id)
        session.status = "ready"
        session.total_records = parse_result['total_records']
        session.valid_records = parse_result['valid_records']
        session.invalid_records = parse_result['invalid_records']
        session.field_mapping = parse_result['field_mapping']
        session.file_info = {
            'filename': parse_result['filename'],
            'file_type': parse_result['file_type'],
            'detected_columns': parse_result['detected_columns']
        }
        
        # Store session
        import_sessions[session_id] = session
        
        return {
            "session_id": session_id,
            "file_info": session.file_info,
            "total_records": session.total_records,
            "valid_records_count": len(session.valid_records),
            "invalid_records_count": len(session.invalid_records),
            "field_mapping": session.field_mapping,
            "preview_records": session.valid_records[:5],  # First 5 valid records for preview
            "invalid_records": session.invalid_records[:10],  # First 10 invalid records
            "status": "ready"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing file: {str(e)}"
        )

@router.post("/confirm/{session_id}", response_model=dict)
async def confirm_import(
    session_id: str,
    background_tasks: BackgroundTasks,
    source_id: Optional[int] = Form(None),
    default_status: str = Form("new"),
    default_priority: str = Form("medium"),
    skip_duplicates: bool = Form(True),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Confirm and start the import process
    
    This endpoint:
    1. Validates the import session
    2. Starts background import process
    3. Returns import job status
    """
    
    # Get import session
    session = import_sessions.get(session_id)
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Import session not found or expired"
        )
    
    # Verify user owns this session
    if session.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have access to this import session"
        )
    
    # Verify session is ready
    if session.status != "ready":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Import session is not ready. Current status: {session.status}"
        )
    
    # Validate source_id if provided
    if source_id:
        source = db.query(LeadSource).filter(
            LeadSource.id == source_id,
            LeadSource.organization_id == session.organization_id
        ).first()
        if not source:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Lead source not found"
            )
    
    # Update session status
    session.status = "importing"
    
    # Start background import
    background_tasks.add_task(
        process_import,
        session_id,
        source_id,
        default_status,
        default_priority,
        skip_duplicates
    )
    
    return {
        "session_id": session_id,
        "status": "importing",
        "message": "Import started. Use the status endpoint to check progress."
    }

@router.get("/status/{session_id}", response_model=dict)
async def get_import_status(
    session_id: str,
    current_user: User = Depends(get_current_user)
):
    """
    Get import status and progress
    """
    
    session = import_sessions.get(session_id)
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Import session not found or expired"
        )
    
    # Verify user owns this session
    if session.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have access to this import session"
        )
    
    return {
        "session_id": session_id,
        "status": session.status,
        "total_records": session.total_records,
        "valid_records_count": len(session.valid_records),
        "imported_count": session.imported_count,
        "failed_count": session.failed_count,
        "progress_percentage": (
            (session.imported_count + session.failed_count) / len(session.valid_records) * 100
            if session.valid_records else 0
        ),
        "errors": session.errors,
        "created_at": session.created_at.isoformat()
    }

@router.delete("/session/{session_id}")
async def delete_import_session(
    session_id: str,
    current_user: User = Depends(get_current_user)
):
    """
    Delete import session and cleanup
    """
    
    session = import_sessions.get(session_id)
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Import session not found"
        )
    
    # Verify user owns this session
    if session.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have access to this import session"
        )
    
    # Delete session
    del import_sessions[session_id]
    
    return {"message": "Import session deleted successfully"}

@router.get("/history", response_model=List[dict])
async def get_import_history(
    current_user: User = Depends(get_current_user)
):
    """
    Get import history for current user
    """
    
    user_sessions = []
    for session_id, session in import_sessions.items():
        if session.user_id == current_user.id:
            user_sessions.append({
                "session_id": session_id,
                "status": session.status,
                "file_info": session.file_info,
                "total_records": session.total_records,
                "imported_count": session.imported_count,
                "failed_count": session.failed_count,
                "created_at": session.created_at.isoformat()
            })
    
    # Sort by creation date (newest first)
    user_sessions.sort(key=lambda x: x['created_at'], reverse=True)
    
    return user_sessions

async def process_import(
    session_id: str,
    source_id: Optional[int],
    default_status: str,
    default_priority: str,
    skip_duplicates: bool
):
    """
    Background task to process the import
    """
    
    session = import_sessions.get(session_id)
    if not session:
        return
    
    try:
        from app.core.database import get_db
        db = next(get_db())
        
        session.imported_count = 0
        session.failed_count = 0
        session.errors = []
        
        for record in session.valid_records:
            try:
                # Prepare lead data
                lead_data = {
                    'organization_id': session.organization_id,
                    'source_id': source_id,
                    'status': record.get('status', default_status),
                    'priority': record.get('priority', default_priority),
                    **record
                }
                
                # Check for duplicates if skip_duplicates is True
                if skip_duplicates and 'email' in lead_data:
                    existing_lead = db.query(Lead).filter(
                        Lead.email == lead_data['email'],
                        Lead.organization_id == session.organization_id,
                        Lead.is_active == True
                    ).first()
                    
                    if existing_lead:
                        session.failed_count += 1
                        session.errors.append(f"Duplicate email: {lead_data['email']}")
                        continue
                
                # Create lead
                lead = Lead(**lead_data, created_by_user_id=session.user_id)
                db.add(lead)
                db.flush()
                
                session.imported_count += 1
                
            except Exception as e:
                session.failed_count += 1
                session.errors.append(f"Error importing record: {str(e)}")
        
        db.commit()
        session.status = "completed"
        
    except Exception as e:
        session.status = "failed"
        session.errors.append(f"Import failed: {str(e)}")
    
    finally:
        if 'db' in locals():
            db.close()

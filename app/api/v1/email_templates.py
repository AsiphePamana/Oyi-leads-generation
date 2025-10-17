from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from typing import List, Optional
import json

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.email_template import EmailTemplate, TemplateType
from app.models.organization import Organization
from app.schemas.email_template import (
    EmailTemplateCreate, EmailTemplateUpdate, EmailTemplateResponse,
    EmailTemplateList, EmailTemplateVariables
)

router = APIRouter()


@router.post("/", response_model=EmailTemplateResponse, status_code=status.HTTP_201_CREATED)
async def create_email_template(
    template_data: EmailTemplateCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new email template"""
    
    # Verify organization access
    organization = db.query(Organization).filter(Organization.id == template_data.organization_id).first()
    if not organization:
        raise HTTPException(status_code=404, detail="Organization not found")
    
    # TODO: Add organization membership check
    
    # Check if template name already exists in organization
    existing_template = db.query(EmailTemplate).filter(
        EmailTemplate.name == template_data.name,
        EmailTemplate.organization_id == template_data.organization_id
    ).first()
    
    if existing_template:
        raise HTTPException(
            status_code=400, 
            detail="Template with this name already exists in the organization"
        )
    
    # Create template
    template = EmailTemplate(
        name=template_data.name,
        description=template_data.description,
        template_type=template_data.template_type,
        subject=template_data.subject,
        html_content=template_data.html_content,
        text_content=template_data.text_content,
        variables=template_data.variables,
        is_active=template_data.is_active,
        is_default=template_data.is_default,
        created_by_id=current_user.id,
        organization_id=template_data.organization_id
    )
    
    db.add(template)
    db.commit()
    db.refresh(template)
    
    return template


@router.get("/", response_model=EmailTemplateList)
async def get_email_templates(
    organization_id: int = Query(..., description="Organization ID"),
    template_type: Optional[TemplateType] = Query(None, description="Filter by template type"),
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
    search: Optional[str] = Query(None, description="Search in name and description"),
    page: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(50, ge=1, le=100, description="Items per page"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get email templates with filtering and pagination"""
    
    # Base query
    query = db.query(EmailTemplate).filter(
        EmailTemplate.organization_id == organization_id
    )
    
    # Apply filters
    if template_type:
        query = query.filter(EmailTemplate.template_type == template_type)
    
    if is_active is not None:
        query = query.filter(EmailTemplate.is_active == is_active)
    
    if search:
        search_term = f"%{search}%"
        query = query.filter(
            (EmailTemplate.name.ilike(search_term)) |
            (EmailTemplate.description.ilike(search_term))
        )
    
    # Get total count
    total = query.count()
    
    # Apply pagination
    offset = (page - 1) * per_page
    templates = query.offset(offset).limit(per_page).all()
    
    # Calculate pagination info
    pages = (total + per_page - 1) // per_page
    
    return EmailTemplateList(
        templates=templates,
        total=total,
        page=page,
        per_page=per_page,
        pages=pages
    )


@router.get("/{template_id}", response_model=EmailTemplateResponse)
async def get_email_template(
    template_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get a specific email template"""
    
    template = db.query(EmailTemplate).filter(EmailTemplate.id == template_id).first()
    if not template:
        raise HTTPException(status_code=404, detail="Email template not found")
    
    # TODO: Add organization membership check
    
    return template


@router.put("/{template_id}", response_model=EmailTemplateResponse)
async def update_email_template(
    template_id: int,
    template_data: EmailTemplateUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update an email template"""
    
    template = db.query(EmailTemplate).filter(EmailTemplate.id == template_id).first()
    if not template:
        raise HTTPException(status_code=404, detail="Email template not found")
    
    # TODO: Add organization membership check
    
    # Check for name conflicts if name is being updated
    if template_data.name and template_data.name != template.name:
        existing_template = db.query(EmailTemplate).filter(
            EmailTemplate.name == template_data.name,
            EmailTemplate.organization_id == template.organization_id,
            EmailTemplate.id != template_id
        ).first()
        
        if existing_template:
            raise HTTPException(
                status_code=400,
                detail="Template with this name already exists in the organization"
            )
    
    # Update fields
    update_data = template_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(template, field, value)
    
    db.commit()
    db.refresh(template)
    
    return template


@router.delete("/{template_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_email_template(
    template_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete an email template"""
    
    template = db.query(EmailTemplate).filter(EmailTemplate.id == template_id).first()
    if not template:
        raise HTTPException(status_code=404, detail="Email template not found")
    
    # TODO: Add organization membership check
    
    # Check if template is being used by any campaigns
    from app.models.campaign import Campaign
    campaigns_using_template = db.query(Campaign).filter(
        Campaign.email_template_id == template_id
    ).count()
    
    if campaigns_using_template > 0:
        raise HTTPException(
            status_code=400,
            detail=f"Cannot delete template. It is being used by {campaigns_using_template} campaign(s)"
        )
    
    db.delete(template)
    db.commit()


@router.post("/{template_id}/duplicate", response_model=EmailTemplateResponse)
async def duplicate_email_template(
    template_id: int,
    new_name: str = Query(..., description="Name for the duplicated template"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Duplicate an email template"""
    
    original_template = db.query(EmailTemplate).filter(EmailTemplate.id == template_id).first()
    if not original_template:
        raise HTTPException(status_code=404, detail="Email template not found")
    
    # Check if new name already exists
    existing_template = db.query(EmailTemplate).filter(
        EmailTemplate.name == new_name,
        EmailTemplate.organization_id == original_template.organization_id
    ).first()
    
    if existing_template:
        raise HTTPException(
            status_code=400,
            detail="Template with this name already exists in the organization"
        )
    
    # Create duplicate
    duplicate_template = EmailTemplate(
        name=new_name,
        description=f"Copy of {original_template.name}",
        template_type=original_template.template_type,
        subject=original_template.subject,
        html_content=original_template.html_content,
        text_content=original_template.text_content,
        variables=original_template.variables,
        is_active=True,
        is_default=False,  # Duplicates are never default
        created_by_id=current_user.id,
        organization_id=original_template.organization_id
    )
    
    db.add(duplicate_template)
    db.commit()
    db.refresh(duplicate_template)
    
    return duplicate_template


@router.get("/{template_id}/variables")
async def get_template_variables(
    template_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Extract variables from a specific template"""
    
    template = db.query(EmailTemplate).filter(EmailTemplate.id == template_id).first()
    if not template:
        raise HTTPException(status_code=404, detail="Email template not found")
    
    # Extract variables from template content
    import re
    variables = set()
    
    # Find all {{variable}} patterns
    for content in [template.subject, template.html_content, template.text_content]:
        if content:
            matches = re.findall(r'\{\{(\w+)\}\}', content)
            variables.update(matches)
    
    return {
        "template_id": template_id,
        "variables": sorted(list(variables))
    }


@router.get("/variables/available", response_model=EmailTemplateVariables)
async def get_available_template_variables():
    """Get available template variables for email templates"""
    
    return EmailTemplateVariables()


@router.post("/{template_id}/preview")
async def preview_email_template(
    template_id: int,
    lead_id: Optional[int] = Query(None, description="Lead ID for variable substitution"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Preview an email template with variable substitution"""
    from app.models.lead import Lead
    from app.services.email_service import email_service
    
    template = db.query(EmailTemplate).filter(EmailTemplate.id == template_id).first()
    if not template:
        raise HTTPException(status_code=404, detail="Email template not found")
    
    # Get sample data for preview
    preview_data = {
        "subject": template.subject,
        "html_content": template.html_content,
        "text_content": template.text_content
    }
    
    # If lead_id is provided, use real lead data for preview
    if lead_id:
        lead = db.query(Lead).filter(Lead.id == lead_id).first()
        if lead:
            # Get organization and user for variable substitution
            organization = db.query(Organization).filter(Organization.id == template.organization_id).first()
            
            # Create a mock EmailSend for variable preparation
            class MockEmailSend:
                tracking_id = "preview-tracking-id"
            
            mock_email_send = MockEmailSend()
            
            # Prepare variables
            variables = email_service.prepare_email_variables(
                lead, current_user, organization, mock_email_send
            )
            
            # Render template content
            preview_data["subject"] = email_service.render_template_content(template.subject, variables)
            if template.html_content:
                preview_data["html_content"] = email_service.render_template_content(template.html_content, variables)
            if template.text_content:
                preview_data["text_content"] = email_service.render_template_content(template.text_content, variables)
            
            preview_data["variables_used"] = variables
    else:
        # Use sample data for preview
        sample_variables = {
            "first_name": "John",
            "last_name": "Doe",
            "full_name": "John Doe",
            "email": "john.doe@example.com",
            "company": "Example Corp",
            "job_title": "Marketing Manager",
            "organization_name": "Your Organization",
            "sender_first_name": current_user.first_name or "Your",
            "sender_last_name": current_user.last_name or "Name",
            "current_date": "December 15, 2023"
        }
        
        preview_data["subject"] = email_service.render_template_content(template.subject, sample_variables)
        if template.html_content:
            preview_data["html_content"] = email_service.render_template_content(template.html_content, sample_variables)
        if template.text_content:
            preview_data["text_content"] = email_service.render_template_content(template.text_content, sample_variables)
        
        preview_data["variables_used"] = sample_variables
    
    return preview_data

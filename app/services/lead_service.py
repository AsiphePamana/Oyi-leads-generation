from typing import List, Optional
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_, or_, func, desc, asc
from fastapi import HTTPException, status
from datetime import datetime, timezone

from app.models.lead import Lead, LeadStatus, LeadPriority
from app.models.lead_source import LeadSource
from app.models.lead_note import LeadActivity, ActivityType
from app.models.user import User
from app.models.organization import Organization
from app.models.team import Team
from app.schemas.lead import (
    LeadCreate, LeadUpdate, LeadResponse, LeadListItem, 
    LeadFilters, BulkLeadUpdate, LeadStats
)
from app.core.errors import raise_not_found, raise_forbidden, raise_bad_request

class LeadService:
    @staticmethod
    def create_lead(db: Session, lead_data: LeadCreate, current_user: User) -> Lead:
        """Create a new lead"""
        
        # Verify user has access to the organization
        from app.models.associations import UserOrganization
        user_org = db.query(Organization).join(UserOrganization).filter(
            Organization.id == lead_data.organization_id,
            UserOrganization.user_id == current_user.id
        ).first()
        
        if not user_org:
            raise_forbidden()
        
        # Check for duplicate email in the same organization
        existing_lead = db.query(Lead).filter(
            Lead.email == lead_data.email,
            Lead.organization_id == lead_data.organization_id,
            Lead.is_active == True
        ).first()
        
        if existing_lead:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="A lead with this email already exists in this organization"
            )
        
        # Create the lead
        lead = Lead(
            **lead_data.model_dump(),
            created_by_user_id=current_user.id
        )
        
        db.add(lead)
        db.flush()  # Get the ID
        
        # Create activity record
        activity = LeadActivity(
            lead_id=lead.id,
            activity_type=ActivityType.CREATED,
            title="Lead Created",
            description=f"Lead created by {current_user.first_name or current_user.email}",
            is_system_generated=True,
            created_by_user_id=current_user.id
        )
        db.add(activity)
        
        db.commit()
        db.refresh(lead)
        return lead
    
    @staticmethod
    def get_lead(db: Session, lead_id: int, current_user: User) -> Lead:
        """Get a single lead by ID"""
        
        lead = db.query(Lead).options(
            joinedload(Lead.source),
            joinedload(Lead.assigned_to),
            joinedload(Lead.team),
            joinedload(Lead.organization)
        ).filter(Lead.id == lead_id).first()
        
        if not lead:
            raise_not_found()
        
        # Check user has access to this lead's organization
        from app.models.associations import UserOrganization
        user_org = db.query(Organization).join(UserOrganization).filter(
            Organization.id == lead.organization_id,
            UserOrganization.user_id == current_user.id
        ).first()
        
        if not user_org:
            raise_not_found()  # Don't reveal that lead exists
        
        return lead
    
    @staticmethod
    def get_leads(
        db: Session, 
        current_user: User,
        filters: Optional[LeadFilters] = None,
        skip: int = 0,
        limit: int = 100,
        sort_by: str = "created_at",
        sort_order: str = "desc"
    ) -> tuple[List[Lead], int]:
        """Get leads with filtering and pagination"""
        
        # Base query - only leads from user's organizations
        from app.models.associations import UserOrganization
        query = db.query(Lead).join(Organization).join(UserOrganization).filter(
            UserOrganization.user_id == current_user.id,
            Lead.is_active == True
        )
        
        # Apply filters
        if filters:
            if filters.status:
                query = query.filter(Lead.status.in_(filters.status))
            
            if filters.email_outreach_status:
                query = query.filter(Lead.email_outreach_status.in_(filters.email_outreach_status))
            
            if filters.priority:
                query = query.filter(Lead.priority.in_(filters.priority))
            
            if filters.assigned_to_user_id:
                query = query.filter(Lead.assigned_to_user_id == filters.assigned_to_user_id)
            
            if filters.team_id:
                query = query.filter(Lead.team_id == filters.team_id)
            
            if filters.source_id:
                query = query.filter(Lead.source_id == filters.source_id)
            
            if filters.is_qualified is not None:
                query = query.filter(Lead.is_qualified == filters.is_qualified)
            
            if filters.min_score is not None:
                query = query.filter(Lead.lead_score >= filters.min_score)
            
            if filters.max_score is not None:
                query = query.filter(Lead.lead_score <= filters.max_score)
            
            if filters.created_after:
                query = query.filter(Lead.created_at >= filters.created_after)
            
            if filters.created_before:
                query = query.filter(Lead.created_at <= filters.created_before)
            
            if filters.search:
                search_term = f"%{filters.search}%"
                query = query.filter(
                    or_(
                        Lead.first_name.ilike(search_term),
                        Lead.last_name.ilike(search_term),
                        Lead.email.ilike(search_term),
                        Lead.company.ilike(search_term)
                    )
                )
        
        # Get total count
        total = query.count()
        
        # Apply sorting
        sort_column = getattr(Lead, sort_by, Lead.created_at)
        if sort_order.lower() == "desc":
            query = query.order_by(desc(sort_column))
        else:
            query = query.order_by(asc(sort_column))
        
        # Apply pagination
        leads = query.offset(skip).limit(limit).all()
        
        return leads, total
    
    @staticmethod
    def update_lead(db: Session, lead_id: int, lead_data: LeadUpdate, current_user: User) -> Lead:
        """Update a lead"""
        
        lead = LeadService.get_lead(db, lead_id, current_user)
        
        # Track changes for activity log
        changes = []
        update_data = lead_data.model_dump(exclude_unset=True)
        
        for field, new_value in update_data.items():
            old_value = getattr(lead, field)
            if old_value != new_value:
                changes.append({
                    'field': field,
                    'old_value': str(old_value) if old_value is not None else None,
                    'new_value': str(new_value) if new_value is not None else None
                })
        
        # Update the lead
        for field, value in update_data.items():
            setattr(lead, field, value)
        
        # Auto-sync is_qualified field when status changes to/from "qualified"
        if 'status' in update_data:
            if update_data['status'] == LeadStatus.QUALIFIED:
                lead.is_qualified = True
            elif lead.status != LeadStatus.QUALIFIED:
                lead.is_qualified = False
        
        # Create activity records for significant changes
        for change in changes:
            if change['field'] in ['status', 'priority', 'assigned_to_user_id', 'lead_score']:
                activity_type = ActivityType.STATUS_CHANGED if change['field'] == 'status' else ActivityType.ASSIGNED if change['field'] == 'assigned_to_user_id' else ActivityType.SCORE_UPDATED
                
                activity = LeadActivity(
                    lead_id=lead.id,
                    activity_type=activity_type,
                    title=f"{change['field'].replace('_', ' ').title()} Updated",
                    description=f"Changed from {change['old_value']} to {change['new_value']}",
                    old_value=change['old_value'],
                    new_value=change['new_value'],
                    is_system_generated=True,
                    created_by_user_id=current_user.id
                )
                db.add(activity)
        
        db.commit()
        db.refresh(lead)
        return lead
    
    @staticmethod
    def delete_lead(db: Session, lead_id: int, current_user: User) -> bool:
        """Soft delete a lead"""
        
        lead = LeadService.get_lead(db, lead_id, current_user)
        
        # Soft delete
        lead.is_active = False
        
        # Create activity record
        activity = LeadActivity(
            lead_id=lead.id,
            activity_type=ActivityType.CREATED,  # We'll use CREATED as a generic activity type
            title="Lead Deleted",
            description=f"Lead deleted by {current_user.first_name or current_user.email}",
            is_system_generated=True,
            created_by_user_id=current_user.id
        )
        db.add(activity)
        
        db.commit()
        return True
    
    @staticmethod
    def bulk_update_leads(db: Session, bulk_data: BulkLeadUpdate, current_user: User) -> int:
        """Bulk update multiple leads"""
        
        # Get leads that user has access to
        from app.models.associations import UserOrganization
        leads = db.query(Lead).join(Organization).join(UserOrganization).filter(
            Lead.id.in_(bulk_data.lead_ids),
            UserOrganization.user_id == current_user.id,
            Lead.is_active == True
        ).all()
        
        if not leads:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No accessible leads found with the provided IDs"
            )
        
        update_data = bulk_data.model_dump(exclude={'lead_ids'}, exclude_unset=True)
        updated_count = 0
        
        for lead in leads:
            # Apply updates
            for field, value in update_data.items():
                if hasattr(lead, field):
                    setattr(lead, field, value)
            
            # Auto-sync is_qualified field when status changes to/from "qualified"
            if 'status' in update_data:
                if update_data['status'] == LeadStatus.QUALIFIED:
                    lead.is_qualified = True
                elif lead.status != LeadStatus.QUALIFIED:
                    # If changing away from qualified, unmark is_qualified
                    lead.is_qualified = False
            
            # Create activity record
            activity = LeadActivity(
                lead_id=lead.id,
                activity_type=ActivityType.ASSIGNED,  # Generic bulk update activity
                title="Bulk Update",
                description=f"Lead updated via bulk operation by {current_user.first_name or current_user.email}",
                is_system_generated=True,
                created_by_user_id=current_user.id
            )
            db.add(activity)
            updated_count += 1
        
        db.commit()
        return updated_count
    
    @staticmethod
    def get_lead_stats(db: Session, current_user: User, organization_id: Optional[int] = None) -> LeadStats:
        """Get lead statistics for dashboard"""
        
        # Base query - user's organizations
        from app.models.associations import UserOrganization
        base_query = db.query(Lead).join(Organization).join(UserOrganization).filter(
            UserOrganization.user_id == current_user.id,
            Lead.is_active == True
        )
        
        if organization_id:
            base_query = base_query.filter(Lead.organization_id == organization_id)
        
        # Calculate statistics
        total_leads = base_query.count()
        new_leads = base_query.filter(Lead.status == LeadStatus.NEW).count()
        qualified_leads = base_query.filter(Lead.is_qualified == True).count()
        hot_leads = base_query.filter(
            or_(
                Lead.priority.in_([LeadPriority.HIGH, LeadPriority.URGENT]),
                Lead.lead_score >= 80
            )
        ).count()
        
        # Leads this month
        current_month = datetime.now(timezone.utc).replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        leads_this_month = base_query.filter(Lead.created_at >= current_month).count()
        
        # Conversion rate
        conversion_rate = (qualified_leads / total_leads * 100) if total_leads > 0 else 0.0
        
        # Average lead score
        avg_score_result = base_query.with_entities(func.avg(Lead.lead_score)).scalar()
        average_lead_score = float(avg_score_result) if avg_score_result else 0.0
        
        # Total estimated value
        total_value_result = base_query.with_entities(func.sum(Lead.estimated_value)).scalar()
        total_estimated_value = total_value_result if total_value_result else 0.0
        
        return LeadStats(
            total_leads=total_leads,
            new_leads=new_leads,
            qualified_leads=qualified_leads,
            hot_leads=hot_leads,
            leads_this_month=leads_this_month,
            conversion_rate=round(conversion_rate, 2),
            average_lead_score=round(average_lead_score, 2),
            total_estimated_value=total_estimated_value
        )

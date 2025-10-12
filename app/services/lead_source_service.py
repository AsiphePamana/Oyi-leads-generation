from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func
from fastapi import HTTPException, status

from app.models.lead_source import LeadSource
from app.models.lead import Lead
from app.models.user import User
from app.models.organization import Organization
from app.schemas.lead_source import LeadSourceCreate, LeadSourceUpdate, LeadSourceResponse, LeadSourceStats

class LeadSourceService:
    @staticmethod
    def create_lead_source(db: Session, source_data: LeadSourceCreate, current_user: User) -> LeadSource:
        """Create a new lead source"""
        
        # Verify user has access to the organization
        user_org = db.query(Organization).join(Organization.user_organizations).filter(
            Organization.id == source_data.organization_id,
            Organization.user_organizations.any(user_id=current_user.id)
        ).first()
        
        if not user_org:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You don't have access to this organization"
            )
        
        # Check for duplicate name in the same organization
        existing_source = db.query(LeadSource).filter(
            LeadSource.name == source_data.name,
            LeadSource.organization_id == source_data.organization_id
        ).first()
        
        if existing_source:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="A lead source with this name already exists in this organization"
            )
        
        # Check for duplicate tracking code if provided
        if source_data.tracking_code:
            existing_tracking = db.query(LeadSource).filter(
                LeadSource.tracking_code == source_data.tracking_code,
                LeadSource.organization_id == source_data.organization_id
            ).first()
            
            if existing_tracking:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="A lead source with this tracking code already exists in this organization"
                )
        
        # Create the lead source
        lead_source = LeadSource(
            **source_data.model_dump(),
            created_by_user_id=current_user.id
        )
        
        db.add(lead_source)
        db.commit()
        db.refresh(lead_source)
        return lead_source
    
    @staticmethod
    def get_lead_source(db: Session, source_id: int, current_user: User) -> LeadSource:
        """Get a single lead source by ID"""
        
        source = db.query(LeadSource).filter(LeadSource.id == source_id).first()
        
        if not source:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Lead source not found"
            )
        
        # Check user has access to this source's organization
        user_org = db.query(Organization).join(Organization.user_organizations).filter(
            Organization.id == source.organization_id,
            Organization.user_organizations.any(user_id=current_user.id)
        ).first()
        
        if not user_org:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You don't have access to this lead source"
            )
        
        return source
    
    @staticmethod
    def get_lead_sources(
        db: Session, 
        current_user: User,
        organization_id: Optional[int] = None,
        is_active: Optional[bool] = None,
        skip: int = 0,
        limit: int = 100
    ) -> List[LeadSource]:
        """Get lead sources with filtering"""
        
        # Base query - only sources from user's organizations
        query = db.query(LeadSource).join(Organization).join(Organization.user_organizations).filter(
            Organization.user_organizations.any(user_id=current_user.id)
        )
        
        # Apply filters
        if organization_id:
            # Verify user has access to this specific organization
            user_org = db.query(Organization).join(Organization.user_organizations).filter(
                Organization.id == organization_id,
                Organization.user_organizations.any(user_id=current_user.id)
            ).first()
            
            if not user_org:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You don't have access to this organization"
                )
            
            query = query.filter(LeadSource.organization_id == organization_id)
        
        if is_active is not None:
            query = query.filter(LeadSource.is_active == is_active)
        
        # Apply pagination and ordering
        sources = query.order_by(LeadSource.name).offset(skip).limit(limit).all()
        return sources
    
    @staticmethod
    def update_lead_source(db: Session, source_id: int, source_data: LeadSourceUpdate, current_user: User) -> LeadSource:
        """Update a lead source"""
        
        source = LeadSourceService.get_lead_source(db, source_id, current_user)
        
        # Check for duplicate name if name is being updated
        update_data = source_data.model_dump(exclude_unset=True)
        
        if 'name' in update_data and update_data['name'] != source.name:
            existing_source = db.query(LeadSource).filter(
                LeadSource.name == update_data['name'],
                LeadSource.organization_id == source.organization_id,
                LeadSource.id != source.id
            ).first()
            
            if existing_source:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="A lead source with this name already exists in this organization"
                )
        
        # Check for duplicate tracking code if tracking code is being updated
        if 'tracking_code' in update_data and update_data['tracking_code'] and update_data['tracking_code'] != source.tracking_code:
            existing_tracking = db.query(LeadSource).filter(
                LeadSource.tracking_code == update_data['tracking_code'],
                LeadSource.organization_id == source.organization_id,
                LeadSource.id != source.id
            ).first()
            
            if existing_tracking:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="A lead source with this tracking code already exists in this organization"
                )
        
        # Update the source
        for field, value in update_data.items():
            setattr(source, field, value)
        
        db.commit()
        db.refresh(source)
        return source
    
    @staticmethod
    def delete_lead_source(db: Session, source_id: int, current_user: User) -> bool:
        """Delete a lead source (soft delete by deactivating)"""
        
        source = LeadSourceService.get_lead_source(db, source_id, current_user)
        
        # Check if there are active leads using this source
        active_leads_count = db.query(Lead).filter(
            Lead.source_id == source.id,
            Lead.is_active == True
        ).count()
        
        if active_leads_count > 0:
            # Soft delete - just deactivate
            source.is_active = False
            db.commit()
            return True
        else:
            # Hard delete if no active leads are using it
            db.delete(source)
            db.commit()
            return True
    
    @staticmethod
    def get_lead_source_stats(db: Session, current_user: User, organization_id: Optional[int] = None) -> List[LeadSourceStats]:
        """Get lead source statistics"""
        
        # Base query for sources
        sources_query = db.query(LeadSource).join(Organization).join(Organization.user_organizations).filter(
            Organization.user_organizations.any(user_id=current_user.id),
            LeadSource.is_active == True
        )
        
        if organization_id:
            sources_query = sources_query.filter(LeadSource.organization_id == organization_id)
        
        sources = sources_query.all()
        stats = []
        
        for source in sources:
            # Get lead statistics for this source
            total_leads = db.query(Lead).filter(
                Lead.source_id == source.id,
                Lead.is_active == True
            ).count()
            
            qualified_leads = db.query(Lead).filter(
                Lead.source_id == source.id,
                Lead.is_active == True,
                Lead.is_qualified == True
            ).count()
            
            conversion_percentage = (qualified_leads / total_leads * 100) if total_leads > 0 else 0.0
            
            # Calculate ROI if cost data is available
            roi = None
            total_cost = None
            
            if source.monthly_cost and source.monthly_cost > 0:
                total_cost = source.monthly_cost
                if qualified_leads > 0 and source.cost_per_lead:
                    # Simple ROI calculation - this would be more complex in real scenarios
                    roi = ((qualified_leads * 1000) - total_cost) / total_cost * 100  # Assuming $10 value per qualified lead
            
            stats.append(LeadSourceStats(
                id=source.id,
                name=source.name,
                type=source.type,
                total_leads=total_leads,
                qualified_leads=qualified_leads,
                conversion_percentage=round(conversion_percentage, 2),
                cost_per_lead=source.cost_per_lead,
                total_cost=total_cost,
                roi=round(roi, 2) if roi is not None else None
            ))
        
        # Sort by total leads descending
        stats.sort(key=lambda x: x.total_leads, reverse=True)
        return stats
    
    @staticmethod
    def update_source_statistics(db: Session, source_id: int):
        """Update cached statistics for a lead source"""
        
        source = db.query(LeadSource).filter(LeadSource.id == source_id).first()
        if not source:
            return
        
        # Count total and qualified leads
        total_leads = db.query(Lead).filter(
            Lead.source_id == source.id,
            Lead.is_active == True
        ).count()
        
        qualified_leads = db.query(Lead).filter(
            Lead.source_id == source.id,
            Lead.is_active == True,
            Lead.is_qualified == True
        ).count()
        
        conversion_rate = int((qualified_leads / total_leads * 100)) if total_leads > 0 else 0
        
        # Update the source
        source.total_leads = total_leads
        source.qualified_leads = qualified_leads
        source.conversion_rate = conversion_rate
        
        db.commit()

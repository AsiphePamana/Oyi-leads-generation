"""
Trial Management Service
Check and manage trial expirations
"""

import logging
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from typing import Dict, Any, List

from app.models.organization import Organization
from app.models.package import Package

logger = logging.getLogger(__name__)


class TrialService:
    """Service for managing trial periods"""
    
    def check_trial_expiration(self, db: Session, organization: Organization) -> Dict[str, Any]:
        """
        Check if organization's trial has expired
        
        Args:
            db: Database session
            organization: Organization to check
        
        Returns:
            Dict with trial status
        """
        # If no trial dates, not on trial
        if not organization.trial_end_date:
            return {
                "is_trial": False,
                "is_expired": False,
                "days_remaining": None
            }
        
        now = datetime.now(timezone.utc)
        
        # Check if expired
        is_expired = now > organization.trial_end_date
        
        # Calculate days remaining
        if not is_expired:
            delta = organization.trial_end_date - now
            days_remaining = delta.days
        else:
            days_remaining = 0
        
        # Update expired status if needed
        if is_expired and not organization.is_trial_expired:
            organization.is_trial_expired = True
            db.commit()
        
        return {
            "is_trial": True,
            "is_expired": is_expired,
            "days_remaining": days_remaining,
            "trial_start_date": organization.trial_start_date.isoformat() if organization.trial_start_date else None,
            "trial_end_date": organization.trial_end_date.isoformat() if organization.trial_end_date else None
        }
    
    def get_expiring_trials(self, db: Session, days_threshold: int = 3) -> List[Organization]:
        """
        Get organizations with trials expiring soon
        
        Args:
            db: Database session
            days_threshold: Number of days before expiration to include
        
        Returns:
            List of organizations with expiring trials
        """
        now = datetime.now(timezone.utc)
        
        # Get organizations with active trials
        organizations = db.query(Organization).filter(
            Organization.trial_end_date.isnot(None),
            Organization.is_trial_expired == False
        ).all()
        
        expiring = []
        for org in organizations:
            delta = org.trial_end_date - now
            if 0 < delta.days <= days_threshold:
                expiring.append(org)
        
        return expiring
    
    def extend_trial(
        self, 
        db: Session, 
        organization_id: int, 
        additional_days: int
    ) -> Dict[str, Any]:
        """
        Extend trial period for an organization
        
        Args:
            db: Database session
            organization_id: Organization ID
            additional_days: Number of days to extend
        
        Returns:
            Dict with updated trial info
        """
        organization = db.query(Organization).filter(
            Organization.id == organization_id
        ).first()
        
        if not organization:
            return {"success": False, "error": "Organization not found"}
        
        if not organization.trial_end_date:
            return {"success": False, "error": "Organization is not on trial"}
        
        # Extend trial
        from datetime import timedelta
        organization.trial_end_date = organization.trial_end_date + timedelta(days=additional_days)
        organization.is_trial_expired = False
        
        db.commit()
        db.refresh(organization)
        
        return {
            "success": True,
            "message": f"Trial extended by {additional_days} days",
            "new_trial_end_date": organization.trial_end_date.isoformat()
        }
    
    def check_all_trials(self, db: Session) -> Dict[str, Any]:
        """
        Check all organizations for expired trials
        Run this as a background task daily
        
        Args:
            db: Database session
        
        Returns:
            Dict with summary of expired trials
        """
        now = datetime.now(timezone.utc)
        
        # Get all organizations with trial dates
        organizations = db.query(Organization).filter(
            Organization.trial_end_date.isnot(None),
            Organization.is_trial_expired == False
        ).all()
        
        expired_count = 0
        for org in organizations:
            if now > org.trial_end_date:
                org.is_trial_expired = True
                expired_count += 1
                logger.info(f"Trial expired for organization: {org.name} (ID: {org.id})")
        
        if expired_count > 0:
            db.commit()
        
        return {
            "success": True,
            "checked": len(organizations),
            "expired": expired_count
        }


# Global instance
trial_service = TrialService()

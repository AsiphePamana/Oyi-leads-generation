"""
Quota Service - Enforce package limits for organizations
"""
from sqlalchemy.orm import Session
from app.models.user import User
from app.models.organization import Organization
from app.models.associations import UserOrganization
from app.models.package import Package
from app.models.campaign import Campaign
from app.models.lead import Lead
from typing import Optional, Dict, Any, Tuple


class QuotaExceededError(Exception):
    """Raised when a quota limit is exceeded"""
    def __init__(self, message: str, quota_type: str, current: int, limit: int):
        self.message = message
        self.quota_type = quota_type
        self.current = current
        self.limit = limit
        super().__init__(self.message)


class QuotaService:
    """Service for checking and enforcing package quotas"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_user_organization_and_package(self, user: User) -> Tuple[Optional[Organization], Optional[Package]]:
        """Get user's organization and package"""
        user_org = self.db.query(UserOrganization).filter(
            UserOrganization.user_id == user.id,
            UserOrganization.is_active == True
        ).first()
        
        if not user_org:
            return None, None
        
        organization = self.db.query(Organization).filter(
            Organization.id == user_org.organization_id
        ).first()
        
        if not organization or not organization.package_id:
            return organization, None
        
        package = self.db.query(Package).filter(
            Package.id == organization.package_id
        ).first()
        
        return organization, package
    
    def check_campaign_quota(self, user: User, organization_id: int) -> Dict[str, Any]:
        """Check if user can create more campaigns"""
        organization, package = self.get_user_organization_and_package(user)
        
        if not organization or not package:
            raise QuotaExceededError(
                "No active package found. Please select a package to continue.",
                "campaigns",
                0,
                0
            )
        
        # Count current campaigns
        current_campaigns = self.db.query(Campaign).filter(
            Campaign.organization_id == organization_id
        ).count()
        
        limit = package.campaigns_limit
        
        if current_campaigns >= limit:
            raise QuotaExceededError(
                f"Campaign limit reached. Your {package.display_name} package allows {limit} campaigns. Upgrade to create more.",
                "campaigns",
                current_campaigns,
                limit
            )
        
        return {
            "allowed": True,
            "current": current_campaigns,
            "limit": limit,
            "remaining": limit - current_campaigns
        }
    
    def check_team_member_quota(self, user: User, organization_id: int) -> Dict[str, Any]:
        """Check if user can add more team members"""
        organization, package = self.get_user_organization_and_package(user)
        
        if not organization or not package:
            raise QuotaExceededError(
                "No active package found. Please select a package to continue.",
                "team_members",
                0,
                0
            )
        
        # Count current team members
        current_members = self.db.query(UserOrganization).filter(
            UserOrganization.organization_id == organization_id,
            UserOrganization.is_active == True
        ).count()
        
        limit = package.team_members_limit
        
        if current_members >= limit:
            raise QuotaExceededError(
                f"Team member limit reached. Your {package.display_name} package allows {limit} team members. Upgrade to add more.",
                "team_members",
                current_members,
                limit
            )
        
        return {
            "allowed": True,
            "current": current_members,
            "limit": limit,
            "remaining": limit - current_members
        }
    
    def check_lead_generation_quota(self, user: User, organization_id: int, leads_to_generate: int = 1) -> Dict[str, Any]:
        """Check if user can generate more leads"""
        organization, package = self.get_user_organization_and_package(user)
        
        if not organization or not package:
            raise QuotaExceededError(
                "No active package found. Please select a package to continue.",
                "lead_generation",
                0,
                0
            )
        
        # Count current leads
        current_leads = self.db.query(Lead).filter(
            Lead.organization_id == organization_id
        ).count()
        
        limit = package.lead_generation_limit
        
        if current_leads + leads_to_generate > limit:
            raise QuotaExceededError(
                f"Lead generation limit reached. Your {package.display_name} package allows {limit} leads. Upgrade to generate more.",
                "lead_generation",
                current_leads,
                limit
            )
        
        return {
            "allowed": True,
            "current": current_leads,
            "limit": limit,
            "remaining": limit - current_leads
        }
    
    def check_email_sending_quota(self, user: User, organization_id: int, emails_to_send: int = 1) -> Dict[str, Any]:
        """Check if user can send more emails"""
        organization, package = self.get_user_organization_and_package(user)
        
        if not organization or not package:
            raise QuotaExceededError(
                "No active package found. Please select a package to continue.",
                "email_sending",
                0,
                0
            )
        
        # Get current email usage from organization
        current_usage = organization.email_quota_used or 0
        limit = package.email_sending_limit
        
        if current_usage + emails_to_send > limit:
            raise QuotaExceededError(
                f"Email sending limit reached. Your {package.display_name} package allows {limit} emails. Upgrade to send more.",
                "email_sending",
                current_usage,
                limit
            )
        
        return {
            "allowed": True,
            "current": current_usage,
            "limit": limit,
            "remaining": limit - current_usage
        }
    
    def check_feature_access(self, user: User, feature: str) -> bool:
        """Check if user has access to a specific feature"""
        organization, package = self.get_user_organization_and_package(user)
        
        if not organization or not package:
            return False
        
        feature_map = {
            "google_maps": package.allow_google_maps,
            "linkedin": package.allow_linkedin,
            "facebook": package.allow_facebook,
            "ai_email_generation": package.ai_email_generation,
            "ai_response_analysis": package.ai_response_analysis,
            "ai_lead_scoring": package.ai_lead_scoring
        }
        
        return feature_map.get(feature, False)
    
    def get_quota_summary(self, user: User, organization_id: int) -> Dict[str, Any]:
        """Get summary of all quotas for an organization"""
        organization, package = self.get_user_organization_and_package(user)
        
        if not organization or not package:
            return {
                "has_package": False,
                "package": None,
                "quotas": {}
            }
        
        # Count current usage
        campaigns_count = self.db.query(Campaign).filter(
            Campaign.organization_id == organization_id
        ).count()
        
        leads_count = self.db.query(Lead).filter(
            Lead.organization_id == organization_id
        ).count()
        
        team_members_count = self.db.query(UserOrganization).filter(
            UserOrganization.organization_id == organization_id,
            UserOrganization.is_active == True
        ).count()
        
        return {
            "has_package": True,
            "package": {
                "id": package.id,
                "name": package.name,
                "display_name": package.display_name,
                "is_trial": package.is_trial
            },
            "quotas": {
                "campaigns": {
                    "current": campaigns_count,
                    "limit": package.campaigns_limit,
                    "remaining": max(0, package.campaigns_limit - campaigns_count),
                    "exceeded": campaigns_count >= package.campaigns_limit
                },
                "leads": {
                    "current": leads_count,
                    "limit": package.lead_generation_limit,
                    "remaining": max(0, package.lead_generation_limit - leads_count),
                    "exceeded": leads_count >= package.lead_generation_limit
                },
                "emails": {
                    "current": organization.email_quota_used or 0,
                    "limit": package.email_sending_limit,
                    "remaining": max(0, package.email_sending_limit - (organization.email_quota_used or 0)),
                    "exceeded": (organization.email_quota_used or 0) >= package.email_sending_limit
                },
                "team_members": {
                    "current": team_members_count,
                    "limit": package.team_members_limit,
                    "remaining": max(0, package.team_members_limit - team_members_count),
                    "exceeded": team_members_count >= package.team_members_limit
                }
            },
            "features": {
                "google_maps": package.allow_google_maps,
                "linkedin": package.allow_linkedin,
                "facebook": package.allow_facebook,
                "ai_email_generation": package.ai_email_generation,
                "ai_response_analysis": package.ai_response_analysis,
                "ai_lead_scoring": package.ai_lead_scoring
            }
        }

"""
Comprehensive Reporting Service
Generates reports for super admin dashboard: revenue, packages, trials, users, activity
"""

from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_, case, extract
from datetime import datetime, timezone, timedelta
from typing import Optional, Dict, List
import logging

from app.models.user import User, UserRole
from app.models.organization import Organization
from app.models.package import Package
from app.models.package_request import PackageRequest, RequestStatus
from app.models.price_history import PriceHistory
from app.models.user_activity import UserActivity, UserSession
from app.models.campaign import Campaign
from app.models.lead import Lead

logger = logging.getLogger(__name__)

class ReportingService:
    """Service for generating comprehensive reports"""
    
    @staticmethod
    def generate_revenue_report(
        db: Session,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> Dict:
        """
        Generate revenue report
        
        Returns:
            Dict with revenue metrics, package distribution, growth trends
        """
        try:
            if not start_date:
                start_date = datetime.now(timezone.utc) - timedelta(days=30)
            if not end_date:
                end_date = datetime.now(timezone.utc)
            
            # Get all organizations with packages
            orgs_with_packages = db.query(
                Organization,
                Package
            ).join(
                Package, Organization.package_id == Package.id
            ).filter(
                Organization.package_id.isnot(None)
            ).all()
            
            # Calculate metrics
            total_revenue_monthly = sum(pkg.price_monthly for _, pkg in orgs_with_packages if pkg.price_monthly)
            total_revenue_yearly = sum(pkg.price_yearly for _, pkg in orgs_with_packages if pkg.price_yearly)
            
            # Package distribution
            package_distribution = db.query(
                Package.display_name,
                func.count(Organization.id).label('count'),
                Package.price_monthly
            ).join(
                Organization, Package.id == Organization.package_id
            ).group_by(
                Package.id, Package.display_name, Package.price_monthly
            ).all()
            
            # Trial vs Paid
            trial_count = db.query(func.count(Organization.id)).filter(
                and_(
                    Organization.trial_end_date.isnot(None),
                    Organization.trial_end_date >= datetime.now(timezone.utc)
                )
            ).scalar()
            
            paid_count = len(orgs_with_packages) - (trial_count or 0)
            
            return {
                "period": {
                    "start_date": start_date.isoformat(),
                    "end_date": end_date.isoformat()
                },
                "revenue": {
                    "total_monthly_recurring": round(total_revenue_monthly, 2),
                    "total_yearly_recurring": round(total_revenue_yearly, 2),
                    "projected_annual": round(total_revenue_monthly * 12, 2)
                },
                "customers": {
                    "total": len(orgs_with_packages),
                    "trial": trial_count or 0,
                    "paid": paid_count
                },
                "package_distribution": [
                    {
                        "package_name": pkg[0],
                        "customer_count": pkg[1],
                        "monthly_price": pkg[2],
                        "revenue_contribution": round((pkg[1] * pkg[2]), 2)
                    }
                    for pkg in package_distribution
                ],
                "generated_at": datetime.now(timezone.utc).isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error generating revenue report: {e}")
            return {}
    
    @staticmethod
    def generate_package_request_report(
        db: Session,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> Dict:
        """Generate package request report"""
        try:
            if not start_date:
                start_date = datetime.now(timezone.utc) - timedelta(days=30)
            if not end_date:
                end_date = datetime.now(timezone.utc)
            
            # Total requests
            total_requests = db.query(func.count(PackageRequest.id)).filter(
                and_(
                    PackageRequest.requested_at >= start_date,
                    PackageRequest.requested_at <= end_date
                )
            ).scalar()
            
            # Requests by status
            requests_by_status = db.query(
                PackageRequest.status,
                func.count(PackageRequest.id).label('count')
            ).filter(
                and_(
                    PackageRequest.requested_at >= start_date,
                    PackageRequest.requested_at <= end_date
                )
            ).group_by(PackageRequest.status).all()
            
            # Requests by package
            requests_by_package = db.query(
                Package.display_name,
                func.count(PackageRequest.id).label('count')
            ).join(
                Package, PackageRequest.package_id == Package.id
            ).filter(
                and_(
                    PackageRequest.requested_at >= start_date,
                    PackageRequest.requested_at <= end_date
                )
            ).group_by(Package.display_name).all()
            
            # Average approval time
            avg_approval_time = db.query(
                func.avg(
                    func.extract('epoch', PackageRequest.reviewed_at - PackageRequest.requested_at)
                )
            ).filter(
                and_(
                    PackageRequest.requested_at >= start_date,
                    PackageRequest.requested_at <= end_date,
                    PackageRequest.reviewed_at.isnot(None)
                )
            ).scalar()
            
            # Conversion rate
            approved_count = db.query(func.count(PackageRequest.id)).filter(
                and_(
                    PackageRequest.requested_at >= start_date,
                    PackageRequest.requested_at <= end_date,
                    PackageRequest.status == RequestStatus.APPROVED
                )
            ).scalar()
            
            conversion_rate = (approved_count / total_requests * 100) if total_requests > 0 else 0
            
            return {
                "period": {
                    "start_date": start_date.isoformat(),
                    "end_date": end_date.isoformat()
                },
                "summary": {
                    "total_requests": total_requests or 0,
                    "conversion_rate": round(conversion_rate, 2),
                    "average_approval_time_hours": round((avg_approval_time or 0) / 3600, 2)
                },
                "by_status": {status[0].value: status[1] for status in requests_by_status},
                "by_package": [
                    {"package_name": pkg[0], "request_count": pkg[1]}
                    for pkg in requests_by_package
                ],
                "generated_at": datetime.now(timezone.utc).isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error generating package request report: {e}")
            return {}
    
    @staticmethod
    def generate_trial_conversion_report(
        db: Session,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> Dict:
        """Generate trial conversion report"""
        try:
            if not start_date:
                start_date = datetime.now(timezone.utc) - timedelta(days=90)
            if not end_date:
                end_date = datetime.now(timezone.utc)
            
            # Total trials started
            total_trials = db.query(func.count(Organization.id)).filter(
                and_(
                    Organization.trial_start_date >= start_date,
                    Organization.trial_start_date <= end_date
                )
            ).scalar()
            
            # Active trials
            active_trials = db.query(func.count(Organization.id)).filter(
                and_(
                    Organization.trial_start_date >= start_date,
                    Organization.trial_end_date >= datetime.now(timezone.utc),
                    Organization.is_trial_expired == False
                )
            ).scalar()
            
            # Expired trials
            expired_trials = db.query(func.count(Organization.id)).filter(
                and_(
                    Organization.trial_start_date >= start_date,
                    or_(
                        Organization.trial_end_date < datetime.now(timezone.utc),
                        Organization.is_trial_expired == True
                    )
                )
            ).scalar()
            
            # Converted to paid (organizations that had trial but now have non-trial package)
            converted = db.query(func.count(Organization.id)).filter(
                and_(
                    Organization.trial_start_date >= start_date,
                    Organization.package_id.isnot(None)
                )
            ).join(
                Package, Organization.package_id == Package.id
            ).filter(
                Package.is_trial == False
            ).scalar()
            
            # Conversion rate
            conversion_rate = (converted / total_trials * 100) if total_trials > 0 else 0
            
            # Trials expiring soon (next 7 days)
            expiring_soon = db.query(func.count(Organization.id)).filter(
                and_(
                    Organization.trial_end_date >= datetime.now(timezone.utc),
                    Organization.trial_end_date <= datetime.now(timezone.utc) + timedelta(days=7),
                    Organization.is_trial_expired == False
                )
            ).scalar()
            
            return {
                "period": {
                    "start_date": start_date.isoformat(),
                    "end_date": end_date.isoformat()
                },
                "summary": {
                    "total_trials_started": total_trials or 0,
                    "active_trials": active_trials or 0,
                    "expired_trials": expired_trials or 0,
                    "converted_to_paid": converted or 0,
                    "conversion_rate": round(conversion_rate, 2),
                    "expiring_soon_7_days": expiring_soon or 0
                },
                "generated_at": datetime.now(timezone.utc).isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error generating trial conversion report: {e}")
            return {}
    
    @staticmethod
    def generate_user_activity_report(
        db: Session,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> Dict:
        """Generate user activity report"""
        try:
            if not start_date:
                start_date = datetime.now(timezone.utc) - timedelta(days=7)
            if not end_date:
                end_date = datetime.now(timezone.utc)
            
            # Total active users (users with activity in period)
            active_users = db.query(func.count(func.distinct(UserActivity.user_id))).filter(
                and_(
                    UserActivity.created_at >= start_date,
                    UserActivity.created_at <= end_date
                )
            ).scalar()
            
            # Total activities
            total_activities = db.query(func.count(UserActivity.id)).filter(
                and_(
                    UserActivity.created_at >= start_date,
                    UserActivity.created_at <= end_date
                )
            ).scalar()
            
            # Activities by type
            activities_by_type = db.query(
                UserActivity.activity_type,
                func.count(UserActivity.id).label('count')
            ).filter(
                and_(
                    UserActivity.created_at >= start_date,
                    UserActivity.created_at <= end_date
                )
            ).group_by(UserActivity.activity_type).all()
            
            # Total sessions
            total_sessions = db.query(func.count(UserSession.id)).filter(
                and_(
                    UserSession.started_at >= start_date,
                    UserSession.started_at <= end_date
                )
            ).scalar()
            
            # Average session duration
            avg_duration = db.query(func.avg(UserSession.duration_seconds)).filter(
                and_(
                    UserSession.started_at >= start_date,
                    UserSession.started_at <= end_date,
                    UserSession.duration_seconds.isnot(None)
                )
            ).scalar()
            
            # Device distribution
            device_distribution = db.query(
                UserActivity.device_type,
                func.count(func.distinct(UserActivity.user_id)).label('users')
            ).filter(
                and_(
                    UserActivity.created_at >= start_date,
                    UserActivity.created_at <= end_date,
                    UserActivity.device_type.isnot(None)
                )
            ).group_by(UserActivity.device_type).all()
            
            return {
                "period": {
                    "start_date": start_date.isoformat(),
                    "end_date": end_date.isoformat()
                },
                "summary": {
                    "active_users": active_users or 0,
                    "total_activities": total_activities or 0,
                    "total_sessions": total_sessions or 0,
                    "average_session_duration_minutes": round((avg_duration or 0) / 60, 2)
                },
                "activities_by_type": {act[0]: act[1] for act in activities_by_type},
                "device_distribution": {dev[0]: dev[1] for dev in device_distribution},
                "generated_at": datetime.now(timezone.utc).isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error generating user activity report: {e}")
            return {}
    
    @staticmethod
    def generate_comprehensive_dashboard_report(db: Session) -> Dict:
        """Generate comprehensive dashboard report with all metrics"""
        try:
            # Get all reports
            revenue_report = ReportingService.generate_revenue_report(db)
            package_request_report = ReportingService.generate_package_request_report(db)
            trial_report = ReportingService.generate_trial_conversion_report(db)
            activity_report = ReportingService.generate_user_activity_report(db)
            
            # Additional quick stats
            total_users = db.query(func.count(User.id)).scalar()
            total_organizations = db.query(func.count(Organization.id)).scalar()
            total_leads = db.query(func.count(Lead.id)).scalar()
            total_campaigns = db.query(func.count(Campaign.id)).scalar()
            
            return {
                "dashboard_summary": {
                    "total_users": total_users or 0,
                    "total_organizations": total_organizations or 0,
                    "total_leads": total_leads or 0,
                    "total_campaigns": total_campaigns or 0
                },
                "revenue": revenue_report,
                "package_requests": package_request_report,
                "trials": trial_report,
                "user_activity": activity_report,
                "generated_at": datetime.now(timezone.utc).isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error generating comprehensive report: {e}")
            return {}

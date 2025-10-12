from typing import List, Dict, Any, Optional, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_, extract, case, desc, asc
from datetime import datetime, timedelta, timezone
from fastapi import HTTPException, status

from app.models.lead import Lead, LeadStatus, LeadPriority
from app.models.lead_source import LeadSource
from app.models.lead_note import LeadActivity, ActivityType
from app.models.user import User
from app.models.organization import Organization
from app.models.team import Team
from app.models.associations import UserOrganization

class AnalyticsService:
    """Service for comprehensive lead analytics and reporting"""
    
    @staticmethod
    def get_lead_overview(db: Session, current_user: User, organization_id: Optional[int] = None, 
                         days: int = 30) -> Dict[str, Any]:
        """Get comprehensive lead overview with key metrics"""
        
        # Base query for user's organizations
        base_query = db.query(Lead).join(Organization).join(UserOrganization).filter(
            UserOrganization.user_id == current_user.id,
            Lead.is_active == True
        )
        
        if organization_id:
            base_query = base_query.filter(Lead.organization_id == organization_id)
        
        # Date range for trends
        end_date = datetime.now(timezone.utc)
        start_date = end_date - timedelta(days=days)
        
        # Total leads
        total_leads = base_query.count()
        
        # Leads in date range
        period_leads = base_query.filter(Lead.created_at >= start_date).count()
        
        # Previous period for comparison
        prev_start = start_date - timedelta(days=days)
        prev_leads = base_query.filter(
            Lead.created_at >= prev_start,
            Lead.created_at < start_date
        ).count()
        
        # Status distribution
        status_stats = db.query(
            Lead.status,
            func.count(Lead.id).label('count')
        ).filter(
            Lead.id.in_(base_query.with_entities(Lead.id))
        ).group_by(Lead.status).all()
        
        # Priority distribution
        priority_stats = db.query(
            Lead.priority,
            func.count(Lead.id).label('count')
        ).filter(
            Lead.id.in_(base_query.with_entities(Lead.id))
        ).group_by(Lead.priority).all()
        
        # Qualified leads
        qualified_leads = base_query.filter(Lead.is_qualified == True).count()
        
        # Hot leads
        hot_leads = base_query.filter(
            or_(
                Lead.priority.in_([LeadPriority.HIGH, LeadPriority.URGENT]),
                Lead.lead_score >= 80
            )
        ).count()
        
        # Conversion metrics
        closed_won = base_query.filter(Lead.status == LeadStatus.CLOSED_WON).count()
        closed_lost = base_query.filter(Lead.status == LeadStatus.CLOSED_LOST).count()
        
        conversion_rate = (closed_won / total_leads * 100) if total_leads > 0 else 0
        
        # Average lead score
        avg_score = db.query(func.avg(Lead.lead_score)).filter(
            Lead.id.in_(base_query.with_entities(Lead.id))
        ).scalar() or 0
        
        # Total estimated value
        total_value = db.query(func.sum(Lead.estimated_value)).filter(
            Lead.id.in_(base_query.with_entities(Lead.id))
        ).scalar() or 0
        
        # Won value
        won_value = db.query(func.sum(Lead.estimated_value)).filter(
            Lead.id.in_(base_query.with_entities(Lead.id)),
            Lead.status == LeadStatus.CLOSED_WON
        ).scalar() or 0
        
        # Growth calculation
        growth_rate = 0
        if prev_leads > 0:
            growth_rate = ((period_leads - prev_leads) / prev_leads) * 100
        
        return {
            "overview": {
                "total_leads": total_leads,
                "period_leads": period_leads,
                "previous_period_leads": prev_leads,
                "growth_rate": round(growth_rate, 2),
                "qualified_leads": qualified_leads,
                "hot_leads": hot_leads,
                "conversion_rate": round(conversion_rate, 2),
                "average_score": round(avg_score, 1),
                "total_estimated_value": float(total_value),
                "won_value": float(won_value)
            },
            "status_distribution": [
                {"status": status, "count": count} 
                for status, count in status_stats
            ],
            "priority_distribution": [
                {"priority": priority, "count": count} 
                for priority, count in priority_stats
            ],
            "period_days": days,
            "date_range": {
                "start": start_date.isoformat(),
                "end": end_date.isoformat()
            }
        }
    
    @staticmethod
    def get_conversion_funnel(db: Session, current_user: User, organization_id: Optional[int] = None,
                            days: int = 30) -> Dict[str, Any]:
        """Get lead conversion funnel analysis"""
        
        base_query = db.query(Lead).join(Organization).join(UserOrganization).filter(
            UserOrganization.user_id == current_user.id,
            Lead.is_active == True
        )
        
        if organization_id:
            base_query = base_query.filter(Lead.organization_id == organization_id)
        
        # Date filter
        if days > 0:
            start_date = datetime.now(timezone.utc) - timedelta(days=days)
            base_query = base_query.filter(Lead.created_at >= start_date)
        
        # Funnel stages
        funnel_stages = [
            ("new", "New Leads"),
            ("contacted", "Contacted"),
            ("qualified", "Qualified"),
            ("proposal", "Proposal Sent"),
            ("negotiation", "In Negotiation"),
            ("closed_won", "Closed Won"),
            ("closed_lost", "Closed Lost")
        ]
        
        funnel_data = []
        total_leads = base_query.count()
        
        for status, label in funnel_stages:
            count = base_query.filter(Lead.status == status).count()
            percentage = (count / total_leads * 100) if total_leads > 0 else 0
            
            funnel_data.append({
                "stage": status,
                "label": label,
                "count": count,
                "percentage": round(percentage, 2)
            })
        
        # Conversion rates between stages
        conversion_rates = []
        for i in range(len(funnel_data) - 1):
            current_stage = funnel_data[i]
            next_stage = funnel_data[i + 1]
            
            if current_stage["count"] > 0:
                rate = (next_stage["count"] / current_stage["count"]) * 100
            else:
                rate = 0
            
            conversion_rates.append({
                "from_stage": current_stage["stage"],
                "to_stage": next_stage["stage"],
                "rate": round(rate, 2)
            })
        
        return {
            "funnel": funnel_data,
            "conversion_rates": conversion_rates,
            "total_leads": total_leads,
            "overall_conversion": round(
                (funnel_data[-2]["count"] / total_leads * 100) if total_leads > 0 else 0, 2
            )  # closed_won percentage
        }
    
    @staticmethod
    def get_source_performance(db: Session, current_user: User, organization_id: Optional[int] = None,
                             days: int = 30) -> List[Dict[str, Any]]:
        """Get lead source performance analytics"""
        
        base_query = db.query(Lead).join(Organization).join(UserOrganization).filter(
            UserOrganization.user_id == current_user.id,
            Lead.is_active == True
        )
        
        if organization_id:
            base_query = base_query.filter(Lead.organization_id == organization_id)
        
        if days > 0:
            start_date = datetime.now(timezone.utc) - timedelta(days=days)
            base_query = base_query.filter(Lead.created_at >= start_date)
        
        # Source performance query
        source_stats = db.query(
            LeadSource.id,
            LeadSource.name,
            func.count(Lead.id).label('total_leads'),
            func.count(case([(Lead.is_qualified == True, 1)])).label('qualified_leads'),
            func.count(case([(Lead.status == LeadStatus.CLOSED_WON, 1)])).label('won_leads'),
            func.count(case([(Lead.status == LeadStatus.CLOSED_LOST, 1)])).label('lost_leads'),
            func.avg(Lead.lead_score).label('avg_score'),
            func.sum(Lead.estimated_value).label('total_value'),
            func.sum(case([(Lead.status == LeadStatus.CLOSED_WON, Lead.estimated_value)])).label('won_value')
        ).outerjoin(Lead, LeadSource.id == Lead.source_id).filter(
            Lead.id.in_(base_query.with_entities(Lead.id)) if base_query.count() > 0 else True
        ).group_by(LeadSource.id, LeadSource.name).all()
        
        # Calculate performance metrics
        performance_data = []
        for stat in source_stats:
            total = stat.total_leads or 0
            qualified = stat.qualified_leads or 0
            won = stat.won_leads or 0
            lost = stat.lost_leads or 0
            
            qualification_rate = (qualified / total * 100) if total > 0 else 0
            conversion_rate = (won / total * 100) if total > 0 else 0
            close_rate = (won / (won + lost) * 100) if (won + lost) > 0 else 0
            
            performance_data.append({
                "source_id": stat.id,
                "source_name": stat.name,
                "total_leads": total,
                "qualified_leads": qualified,
                "won_leads": won,
                "lost_leads": lost,
                "qualification_rate": round(qualification_rate, 2),
                "conversion_rate": round(conversion_rate, 2),
                "close_rate": round(close_rate, 2),
                "average_score": round(stat.avg_score or 0, 1),
                "total_value": float(stat.total_value or 0),
                "won_value": float(stat.won_value or 0),
                "roi": round(float(stat.won_value or 0), 2)  # Simplified ROI as won value
            })
        
        # Sort by total leads descending
        performance_data.sort(key=lambda x: x["total_leads"], reverse=True)
        
        return performance_data
    
    @staticmethod
    def get_time_series_data(db: Session, current_user: User, organization_id: Optional[int] = None,
                           days: int = 30, interval: str = "day") -> Dict[str, Any]:
        """Get time series data for lead trends"""
        
        base_query = db.query(Lead).join(Organization).join(UserOrganization).filter(
            UserOrganization.user_id == current_user.id,
            Lead.is_active == True
        )
        
        if organization_id:
            base_query = base_query.filter(Lead.organization_id == organization_id)
        
        end_date = datetime.now(timezone.utc)
        start_date = end_date - timedelta(days=days)
        
        # Date truncation based on interval
        if interval == "day":
            date_trunc = func.date(Lead.created_at)
        elif interval == "week":
            date_trunc = func.date_trunc('week', Lead.created_at)
        elif interval == "month":
            date_trunc = func.date_trunc('month', Lead.created_at)
        else:
            date_trunc = func.date(Lead.created_at)
        
        # Time series query
        time_series = db.query(
            date_trunc.label('date'),
            func.count(Lead.id).label('leads_created'),
            func.count(case([(Lead.is_qualified == True, 1)])).label('leads_qualified'),
            func.count(case([(Lead.status == LeadStatus.CLOSED_WON, 1)])).label('leads_won'),
            func.sum(Lead.estimated_value).label('value_created'),
            func.sum(case([(Lead.status == LeadStatus.CLOSED_WON, Lead.estimated_value)])).label('value_won')
        ).filter(
            Lead.id.in_(base_query.with_entities(Lead.id)),
            Lead.created_at >= start_date
        ).group_by(date_trunc).order_by(date_trunc).all()
        
        # Format data
        series_data = []
        for row in time_series:
            series_data.append({
                "date": row.date.isoformat() if row.date else None,
                "leads_created": row.leads_created or 0,
                "leads_qualified": row.leads_qualified or 0,
                "leads_won": row.leads_won or 0,
                "value_created": float(row.value_created or 0),
                "value_won": float(row.value_won or 0)
            })
        
        return {
            "time_series": series_data,
            "interval": interval,
            "date_range": {
                "start": start_date.isoformat(),
                "end": end_date.isoformat()
            },
            "total_points": len(series_data)
        }
    
    @staticmethod
    def get_team_performance(db: Session, current_user: User, organization_id: Optional[int] = None,
                           days: int = 30) -> List[Dict[str, Any]]:
        """Get team performance analytics"""
        
        base_query = db.query(Lead).join(Organization).join(UserOrganization).filter(
            UserOrganization.user_id == current_user.id,
            Lead.is_active == True
        )
        
        if organization_id:
            base_query = base_query.filter(Lead.organization_id == organization_id)
        
        if days > 0:
            start_date = datetime.now(timezone.utc) - timedelta(days=days)
            base_query = base_query.filter(Lead.created_at >= start_date)
        
        # Team performance query
        team_stats = db.query(
            Team.id,
            Team.name,
            func.count(Lead.id).label('total_leads'),
            func.count(case([(Lead.is_qualified == True, 1)])).label('qualified_leads'),
            func.count(case([(Lead.status == LeadStatus.CLOSED_WON, 1)])).label('won_leads'),
            func.avg(Lead.lead_score).label('avg_score'),
            func.sum(Lead.estimated_value).label('total_value'),
            func.sum(case([(Lead.status == LeadStatus.CLOSED_WON, Lead.estimated_value)])).label('won_value')
        ).outerjoin(Lead, Team.id == Lead.team_id).filter(
            Lead.id.in_(base_query.with_entities(Lead.id)) if base_query.count() > 0 else True
        ).group_by(Team.id, Team.name).all()
        
        # Calculate team metrics
        team_data = []
        for stat in team_stats:
            total = stat.total_leads or 0
            qualified = stat.qualified_leads or 0
            won = stat.won_leads or 0
            
            qualification_rate = (qualified / total * 100) if total > 0 else 0
            conversion_rate = (won / total * 100) if total > 0 else 0
            
            team_data.append({
                "team_id": stat.id,
                "team_name": stat.name,
                "total_leads": total,
                "qualified_leads": qualified,
                "won_leads": won,
                "qualification_rate": round(qualification_rate, 2),
                "conversion_rate": round(conversion_rate, 2),
                "average_score": round(stat.avg_score or 0, 1),
                "total_value": float(stat.total_value or 0),
                "won_value": float(stat.won_value or 0)
            })
        
        # Sort by won value descending
        team_data.sort(key=lambda x: x["won_value"], reverse=True)
        
        return team_data
    
    @staticmethod
    def get_activity_analytics(db: Session, current_user: User, organization_id: Optional[int] = None,
                             days: int = 30) -> Dict[str, Any]:
        """Get lead activity analytics"""
        
        # Base query for activities
        activity_query = db.query(LeadActivity).join(Lead).join(Organization).join(UserOrganization).filter(
            UserOrganization.user_id == current_user.id,
            Lead.is_active == True
        )
        
        if organization_id:
            activity_query = activity_query.filter(Lead.organization_id == organization_id)
        
        if days > 0:
            start_date = datetime.now(timezone.utc) - timedelta(days=days)
            activity_query = activity_query.filter(LeadActivity.created_at >= start_date)
        
        # Activity type distribution
        activity_types = db.query(
            LeadActivity.activity_type,
            func.count(LeadActivity.id).label('count')
        ).filter(
            LeadActivity.id.in_(activity_query.with_entities(LeadActivity.id))
        ).group_by(LeadActivity.activity_type).all()
        
        # Daily activity counts
        daily_activities = db.query(
            func.date(LeadActivity.created_at).label('date'),
            func.count(LeadActivity.id).label('count')
        ).filter(
            LeadActivity.id.in_(activity_query.with_entities(LeadActivity.id))
        ).group_by(func.date(LeadActivity.created_at)).order_by(func.date(LeadActivity.created_at)).all()
        
        # Most active leads
        active_leads = db.query(
            Lead.id,
            Lead.first_name,
            Lead.last_name,
            Lead.email,
            func.count(LeadActivity.id).label('activity_count')
        ).join(LeadActivity).filter(
            LeadActivity.id.in_(activity_query.with_entities(LeadActivity.id))
        ).group_by(Lead.id, Lead.first_name, Lead.last_name, Lead.email).order_by(
            desc(func.count(LeadActivity.id))
        ).limit(10).all()
        
        return {
            "activity_types": [
                {"type": activity_type, "count": count}
                for activity_type, count in activity_types
            ],
            "daily_activities": [
                {"date": date.isoformat() if date else None, "count": count}
                for date, count in daily_activities
            ],
            "most_active_leads": [
                {
                    "lead_id": lead.id,
                    "name": f"{lead.first_name} {lead.last_name}",
                    "email": lead.email,
                    "activity_count": lead.activity_count
                }
                for lead in active_leads
            ],
            "total_activities": activity_query.count()
        }

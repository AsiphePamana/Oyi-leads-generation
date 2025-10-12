from typing import Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.services.analytics_service import AnalyticsService

router = APIRouter()

@router.get("/overview", response_model=dict)
def get_lead_overview(
    organization_id: Optional[int] = Query(None, description="Filter by organization ID"),
    days: int = Query(30, ge=1, le=365, description="Number of days to analyze"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get comprehensive lead overview with key metrics
    
    Returns:
    - Total leads and growth metrics
    - Status and priority distributions
    - Conversion rates and performance indicators
    - Estimated value and revenue metrics
    """
    return AnalyticsService.get_lead_overview(db, current_user, organization_id, days)

@router.get("/conversion-funnel", response_model=dict)
def get_conversion_funnel(
    organization_id: Optional[int] = Query(None, description="Filter by organization ID"),
    days: int = Query(30, ge=1, le=365, description="Number of days to analyze"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get lead conversion funnel analysis
    
    Returns:
    - Funnel stages with counts and percentages
    - Conversion rates between stages
    - Overall conversion metrics
    """
    return AnalyticsService.get_conversion_funnel(db, current_user, organization_id, days)

@router.get("/source-performance", response_model=list)
def get_source_performance(
    organization_id: Optional[int] = Query(None, description="Filter by organization ID"),
    days: int = Query(30, ge=1, le=365, description="Number of days to analyze"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get lead source performance analytics
    
    Returns:
    - Performance metrics for each lead source
    - Qualification and conversion rates
    - ROI and value metrics
    """
    return AnalyticsService.get_source_performance(db, current_user, organization_id, days)

@router.get("/time-series", response_model=dict)
def get_time_series_data(
    organization_id: Optional[int] = Query(None, description="Filter by organization ID"),
    days: int = Query(30, ge=1, le=365, description="Number of days to analyze"),
    interval: str = Query("day", regex="^(day|week|month)$", description="Time interval for grouping"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get time series data for lead trends
    
    Returns:
    - Time-based lead creation and conversion data
    - Value trends over time
    - Configurable time intervals (day/week/month)
    """
    return AnalyticsService.get_time_series_data(db, current_user, organization_id, days, interval)

@router.get("/team-performance", response_model=list)
def get_team_performance(
    organization_id: Optional[int] = Query(None, description="Filter by organization ID"),
    days: int = Query(30, ge=1, le=365, description="Number of days to analyze"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get team performance analytics
    
    Returns:
    - Performance metrics for each team
    - Lead conversion and qualification rates
    - Revenue and value metrics by team
    """
    return AnalyticsService.get_team_performance(db, current_user, organization_id, days)

@router.get("/activity-analytics", response_model=dict)
def get_activity_analytics(
    organization_id: Optional[int] = Query(None, description="Filter by organization ID"),
    days: int = Query(30, ge=1, le=365, description="Number of days to analyze"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get lead activity analytics
    
    Returns:
    - Activity type distributions
    - Daily activity trends
    - Most active leads
    - Total activity metrics
    """
    return AnalyticsService.get_activity_analytics(db, current_user, organization_id, days)

@router.get("/dashboard", response_model=dict)
def get_dashboard_data(
    organization_id: Optional[int] = Query(None, description="Filter by organization ID"),
    days: int = Query(30, ge=1, le=365, description="Number of days to analyze"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get comprehensive dashboard data
    
    Returns all key analytics in a single response for dashboard display:
    - Lead overview and metrics
    - Conversion funnel
    - Top performing sources
    - Recent activity trends
    """
    
    # Get all dashboard components
    overview = AnalyticsService.get_lead_overview(db, current_user, organization_id, days)
    funnel = AnalyticsService.get_conversion_funnel(db, current_user, organization_id, days)
    sources = AnalyticsService.get_source_performance(db, current_user, organization_id, days)
    time_series = AnalyticsService.get_time_series_data(db, current_user, organization_id, days, "day")
    activities = AnalyticsService.get_activity_analytics(db, current_user, organization_id, days)
    
    return {
        "overview": overview,
        "conversion_funnel": funnel,
        "top_sources": sources[:5],  # Top 5 sources
        "time_series": time_series,
        "recent_activities": activities,
        "generated_at": "2025-10-12T19:03:00Z",
        "period_days": days,
        "organization_id": organization_id
    }

@router.get("/export", response_model=dict)
def export_analytics_data(
    format: str = Query("json", regex="^(json|csv|excel|pdf)$", description="Export format"),
    organization_id: Optional[int] = Query(None, description="Filter by organization ID"),
    days: int = Query(30, ge=1, le=365, description="Number of days to analyze"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Export analytics data in various formats
    
    Supports:
    - JSON format for API consumption
    - CSV format for spreadsheet analysis
    - Excel format (.xlsx) for advanced spreadsheet analysis
    - PDF format for professional reports and presentations
    """
    
    # Get comprehensive analytics data
    dashboard_data = {
        "overview": AnalyticsService.get_lead_overview(db, current_user, organization_id, days),
        "conversion_funnel": AnalyticsService.get_conversion_funnel(db, current_user, organization_id, days),
        "source_performance": AnalyticsService.get_source_performance(db, current_user, organization_id, days),
        "time_series": AnalyticsService.get_time_series_data(db, current_user, organization_id, days, "day"),
        "team_performance": AnalyticsService.get_team_performance(db, current_user, organization_id, days),
        "activity_analytics": AnalyticsService.get_activity_analytics(db, current_user, organization_id, days)
    }
    
    if format == "json":
        return {
            "format": "json",
            "data": dashboard_data,
            "exported_at": "2025-10-12T19:03:00Z",
            "period_days": days
        }
    
    elif format == "csv":
        # For CSV, we'll return structured data that can be converted to CSV on frontend
        csv_data = {
            "lead_overview": [dashboard_data["overview"]["overview"]],
            "status_distribution": dashboard_data["overview"]["status_distribution"],
            "priority_distribution": dashboard_data["overview"]["priority_distribution"],
            "conversion_funnel": dashboard_data["conversion_funnel"]["funnel"],
            "source_performance": dashboard_data["source_performance"],
            "time_series": dashboard_data["time_series"]["time_series"],
            "team_performance": dashboard_data["team_performance"]
        }
        
        return {
            "format": "csv",
            "data": csv_data,
            "exported_at": "2025-10-12T19:03:00Z",
            "period_days": days,
            "csv_ready": True
        }
    
    elif format == "excel":
        # For Excel, return structured data with formatting information
        excel_data = {
            "workbook": {
                "overview": {
                    "sheet_name": "Lead Overview",
                    "data": [dashboard_data["overview"]["overview"]],
                    "headers": ["Metric", "Value", "Change"],
                    "formatting": {
                        "title": "Lead Analytics Overview",
                        "highlight_growth": True,
                        "currency_fields": ["total_estimated_value", "won_value"]
                    }
                },
                "funnel": {
                    "sheet_name": "Conversion Funnel",
                    "data": dashboard_data["conversion_funnel"]["funnel"],
                    "headers": ["Stage", "Label", "Count", "Percentage"],
                    "formatting": {
                        "title": "Lead Conversion Funnel",
                        "chart_type": "funnel",
                        "percentage_fields": ["percentage"]
                    }
                },
                "sources": {
                    "sheet_name": "Source Performance",
                    "data": dashboard_data["source_performance"],
                    "headers": ["Source", "Total Leads", "Qualified", "Won", "Conversion Rate", "Revenue"],
                    "formatting": {
                        "title": "Lead Source Performance Analysis",
                        "chart_type": "bar",
                        "currency_fields": ["total_value", "won_value"],
                        "percentage_fields": ["qualification_rate", "conversion_rate"]
                    }
                },
                "time_series": {
                    "sheet_name": "Trends Over Time",
                    "data": dashboard_data["time_series"]["time_series"],
                    "headers": ["Date", "Created", "Qualified", "Won", "Value Created", "Value Won"],
                    "formatting": {
                        "title": "Lead Trends Analysis",
                        "chart_type": "line",
                        "currency_fields": ["value_created", "value_won"]
                    }
                },
                "teams": {
                    "sheet_name": "Team Performance",
                    "data": dashboard_data["team_performance"],
                    "headers": ["Team", "Total Leads", "Qualified", "Won", "Conversion Rate", "Revenue"],
                    "formatting": {
                        "title": "Team Performance Comparison",
                        "chart_type": "column",
                        "currency_fields": ["total_value", "won_value"],
                        "percentage_fields": ["qualification_rate", "conversion_rate"]
                    }
                }
            }
        }
        
        return {
            "format": "excel",
            "data": excel_data,
            "exported_at": "2025-10-12T19:03:00Z",
            "period_days": days,
            "excel_ready": True,
            "filename": f"lead_analytics_{days}days.xlsx"
        }
    
    elif format == "pdf":
        # For PDF, return structured data with layout and styling information
        pdf_data = {
            "document": {
                "title": f"Lead Analytics Report - Last {days} Days",
                "subtitle": f"Generated on {dashboard_data['overview']['date_range']['end'][:10]}",
                "organization_id": organization_id,
                "sections": [
                    {
                        "type": "executive_summary",
                        "title": "Executive Summary",
                        "content": {
                            "total_leads": dashboard_data["overview"]["overview"]["total_leads"],
                            "growth_rate": dashboard_data["overview"]["overview"]["growth_rate"],
                            "conversion_rate": dashboard_data["overview"]["overview"]["conversion_rate"],
                            "total_value": dashboard_data["overview"]["overview"]["total_estimated_value"],
                            "won_value": dashboard_data["overview"]["overview"]["won_value"],
                            "key_insights": [
                                f"Total of {dashboard_data['overview']['overview']['total_leads']} leads in pipeline",
                                f"{dashboard_data['overview']['overview']['growth_rate']:+.1f}% growth compared to previous period",
                                f"{dashboard_data['overview']['overview']['conversion_rate']:.1f}% overall conversion rate",
                                f"${dashboard_data['overview']['overview']['won_value']:,.0f} in closed revenue"
                            ]
                        }
                    },
                    {
                        "type": "metrics_grid",
                        "title": "Key Performance Indicators",
                        "content": {
                            "metrics": [
                                {"label": "Total Leads", "value": dashboard_data["overview"]["overview"]["total_leads"], "type": "number"},
                                {"label": "Qualified Leads", "value": dashboard_data["overview"]["overview"]["qualified_leads"], "type": "number"},
                                {"label": "Hot Leads", "value": dashboard_data["overview"]["overview"]["hot_leads"], "type": "number"},
                                {"label": "Conversion Rate", "value": f"{dashboard_data['overview']['overview']['conversion_rate']:.1f}%", "type": "percentage"},
                                {"label": "Pipeline Value", "value": f"${dashboard_data['overview']['overview']['total_estimated_value']:,.0f}", "type": "currency"},
                                {"label": "Revenue Won", "value": f"${dashboard_data['overview']['overview']['won_value']:,.0f}", "type": "currency"},
                                {"label": "Average Score", "value": dashboard_data["overview"]["overview"]["average_score"], "type": "score"},
                                {"label": "Growth Rate", "value": f"{dashboard_data['overview']['overview']['growth_rate']:+.1f}%", "type": "percentage"}
                            ]
                        }
                    },
                    {
                        "type": "funnel_chart",
                        "title": "Conversion Funnel Analysis",
                        "content": {
                            "funnel_data": dashboard_data["conversion_funnel"]["funnel"],
                            "conversion_rates": dashboard_data["conversion_funnel"]["conversion_rates"],
                            "chart_config": {
                                "show_percentages": True,
                                "show_counts": True,
                                "color_scheme": "blue_gradient"
                            }
                        }
                    },
                    {
                        "type": "performance_table",
                        "title": "Top Performing Lead Sources",
                        "content": {
                            "data": dashboard_data["source_performance"][:5],
                            "columns": ["source_name", "total_leads", "conversion_rate", "won_value"],
                            "column_labels": ["Source", "Total Leads", "Conversion Rate", "Revenue Won"],
                            "formatting": {
                                "currency_columns": ["won_value"],
                                "percentage_columns": ["conversion_rate"]
                            }
                        }
                    },
                    {
                        "type": "trend_chart",
                        "title": "Lead Trends Over Time",
                        "content": {
                            "time_series": dashboard_data["time_series"]["time_series"],
                            "chart_config": {
                                "chart_type": "line",
                                "show_grid": True,
                                "legend_position": "top"
                            }
                        }
                    },
                    {
                        "type": "activity_summary",
                        "title": "Recent Activity Summary",
                        "content": {
                            "total_activities": dashboard_data["activity_analytics"]["total_activities"],
                            "activity_types": dashboard_data["activity_analytics"]["activity_types"],
                            "most_active_leads": dashboard_data["activity_analytics"]["most_active_leads"][:5]
                        }
                    }
                ],
                "footer": {
                    "generated_by": "Oyi Lead Generator",
                    "generated_at": "2025-10-12T19:03:00Z",
                    "page_numbers": True
                }
            }
        }
        
        return {
            "format": "pdf",
            "data": pdf_data,
            "exported_at": "2025-10-12T19:03:00Z",
            "period_days": days,
            "pdf_ready": True,
            "filename": f"lead_analytics_report_{days}days.pdf"
        }

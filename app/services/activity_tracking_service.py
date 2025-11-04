"""
Activity Tracking Service
Handles user activity logging, session tracking, and real-time monitoring
"""

from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_
from datetime import datetime, timezone, timedelta
from typing import Optional, Dict, List
import logging
import re

from app.models.user_activity import UserActivity, UserSession
from app.models.user import User

logger = logging.getLogger(__name__)

class ActivityTrackingService:
    """Service for tracking user activity and sessions"""
    
    @staticmethod
    def track_activity(
        db: Session,
        user_id: int,
        activity_type: str,
        activity_name: str,
        activity_category: Optional[str] = None,
        page_url: Optional[str] = None,
        page_title: Optional[str] = None,
        referrer: Optional[str] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
        session_id: Optional[str] = None,
        extra_data: Optional[Dict] = None
    ) -> UserActivity:
        """
        Track a user activity
        
        Args:
            db: Database session
            user_id: User ID
            activity_type: Type of activity ('page_view', 'feature_use', 'api_call', 'action')
            activity_name: Specific action name
            activity_category: Category for grouping
            page_url: Current page URL
            page_title: Page title
            referrer: Referrer URL
            ip_address: User IP address
            user_agent: User agent string
            session_id: Session ID
            extra_data: Additional metadata
        
        Returns:
            UserActivity: Created activity record
        """
        try:
            # Parse user agent
            device_info = ActivityTrackingService._parse_user_agent(user_agent)
            
            # Create activity record
            activity = UserActivity(
                user_id=user_id,
                activity_type=activity_type,
                activity_name=activity_name,
                activity_category=activity_category,
                page_url=page_url,
                page_title=page_title,
                referrer=referrer,
                ip_address=ip_address,
                user_agent=user_agent,
                device_type=device_info.get('device_type'),
                browser=device_info.get('browser'),
                os=device_info.get('os'),
                session_id=session_id,
                extra_data=extra_data
            )
            
            db.add(activity)
            db.commit()
            db.refresh(activity)
            
            # Update session if provided
            if session_id:
                ActivityTrackingService._update_session(db, session_id, activity_type)
            
            logger.info(f"Tracked activity: {activity_type} - {activity_name} for user {user_id}")
            return activity
            
        except Exception as e:
            logger.error(f"Error tracking activity: {e}")
            db.rollback()
            raise
    
    @staticmethod
    def start_session(
        db: Session,
        user_id: int,
        session_id: str,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> UserSession:
        """Start a new user session"""
        try:
            # Parse user agent
            device_info = ActivityTrackingService._parse_user_agent(user_agent)
            
            # Check if session already exists
            existing_session = db.query(UserSession).filter(
                UserSession.session_id == session_id
            ).first()
            
            if existing_session:
                # Reactivate existing session
                existing_session.is_active = 'active'
                existing_session.last_activity_at = datetime.now(timezone.utc)
                db.commit()
                return existing_session
            
            # Create new session
            session = UserSession(
                user_id=user_id,
                session_id=session_id,
                ip_address=ip_address,
                user_agent=user_agent,
                device_type=device_info.get('device_type'),
                browser=device_info.get('browser'),
                os=device_info.get('os'),
                is_active='active'
            )
            
            db.add(session)
            db.commit()
            db.refresh(session)
            
            logger.info(f"Started session {session_id} for user {user_id}")
            return session
            
        except Exception as e:
            logger.error(f"Error starting session: {e}")
            db.rollback()
            raise
    
    @staticmethod
    def end_session(db: Session, session_id: str):
        """End a user session"""
        try:
            session = db.query(UserSession).filter(
                UserSession.session_id == session_id
            ).first()
            
            if session:
                session.ended_at = datetime.now(timezone.utc)
                session.is_active = 'ended'
                
                # Calculate duration
                if session.started_at:
                    duration = (session.ended_at - session.started_at).total_seconds()
                    session.duration_seconds = duration
                
                db.commit()
                logger.info(f"Ended session {session_id}")
                
        except Exception as e:
            logger.error(f"Error ending session: {e}")
            db.rollback()
    
    @staticmethod
    def get_active_sessions(db: Session) -> List[UserSession]:
        """Get all active sessions"""
        try:
            # Consider sessions active if last activity was within 30 minutes
            cutoff_time = datetime.now(timezone.utc) - timedelta(minutes=30)
            
            sessions = db.query(UserSession).filter(
                and_(
                    UserSession.is_active == 'active',
                    UserSession.last_activity_at >= cutoff_time
                )
            ).all()
            
            return sessions
            
        except Exception as e:
            logger.error(f"Error getting active sessions: {e}")
            return []
    
    @staticmethod
    def get_user_activity_summary(
        db: Session,
        user_id: int,
        days: int = 30
    ) -> Dict:
        """Get activity summary for a user"""
        try:
            cutoff_date = datetime.now(timezone.utc) - timedelta(days=days)
            
            # Total activities
            total_activities = db.query(func.count(UserActivity.id)).filter(
                and_(
                    UserActivity.user_id == user_id,
                    UserActivity.created_at >= cutoff_date
                )
            ).scalar()
            
            # Activities by type
            activities_by_type = db.query(
                UserActivity.activity_type,
                func.count(UserActivity.id).label('count')
            ).filter(
                and_(
                    UserActivity.user_id == user_id,
                    UserActivity.created_at >= cutoff_date
                )
            ).group_by(UserActivity.activity_type).all()
            
            # Total sessions
            total_sessions = db.query(func.count(UserSession.id)).filter(
                and_(
                    UserSession.user_id == user_id,
                    UserSession.started_at >= cutoff_date
                )
            ).scalar()
            
            # Average session duration
            avg_duration = db.query(func.avg(UserSession.duration_seconds)).filter(
                and_(
                    UserSession.user_id == user_id,
                    UserSession.started_at >= cutoff_date,
                    UserSession.duration_seconds.isnot(None)
                )
            ).scalar()
            
            return {
                "user_id": user_id,
                "period_days": days,
                "total_activities": total_activities or 0,
                "activities_by_type": {act[0]: act[1] for act in activities_by_type},
                "total_sessions": total_sessions or 0,
                "average_session_duration": round(avg_duration or 0, 2)
            }
            
        except Exception as e:
            logger.error(f"Error getting activity summary: {e}")
            return {}
    
    @staticmethod
    def _parse_user_agent(user_agent: Optional[str]) -> Dict:
        """Parse user agent string to extract device info (simple regex-based)"""
        if not user_agent:
            return {"device_type": None, "browser": None, "os": None}
        
        try:
            ua_lower = user_agent.lower()
            
            # Determine device type
            if 'mobile' in ua_lower or 'android' in ua_lower or 'iphone' in ua_lower:
                device_type = 'mobile'
            elif 'tablet' in ua_lower or 'ipad' in ua_lower:
                device_type = 'tablet'
            else:
                device_type = 'desktop'
            
            # Detect browser
            if 'chrome' in ua_lower and 'edg' not in ua_lower:
                browser = 'Chrome'
            elif 'firefox' in ua_lower:
                browser = 'Firefox'
            elif 'safari' in ua_lower and 'chrome' not in ua_lower:
                browser = 'Safari'
            elif 'edg' in ua_lower:
                browser = 'Edge'
            else:
                browser = 'Unknown'
            
            # Detect OS
            if 'windows' in ua_lower:
                os = 'Windows'
            elif 'mac' in ua_lower or 'darwin' in ua_lower:
                os = 'macOS'
            elif 'linux' in ua_lower:
                os = 'Linux'
            elif 'android' in ua_lower:
                os = 'Android'
            elif 'ios' in ua_lower or 'iphone' in ua_lower or 'ipad' in ua_lower:
                os = 'iOS'
            else:
                os = 'Unknown'
            
            return {
                "device_type": device_type,
                "browser": browser,
                "os": os
            }
            
        except Exception as e:
            logger.error(f"Error parsing user agent: {e}")
            return {"device_type": None, "browser": None, "os": None}
    
    @staticmethod
    def _update_session(db: Session, session_id: str, activity_type: str):
        """Update session metrics"""
        try:
            session = db.query(UserSession).filter(
                UserSession.session_id == session_id
            ).first()
            
            if session:
                session.last_activity_at = datetime.now(timezone.utc)
                session.actions_count += 1
                
                if activity_type == 'page_view':
                    session.page_views += 1
                
                # Update duration
                if session.started_at:
                    duration = (session.last_activity_at - session.started_at).total_seconds()
                    session.duration_seconds = duration
                
                db.commit()
                
        except Exception as e:
            logger.error(f"Error updating session: {e}")
            db.rollback()

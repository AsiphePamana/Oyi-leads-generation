"""
Notification Service
Handles real-time notifications via WebSocket and Redis pub/sub
"""

from typing import Optional, Dict, Any
from sqlalchemy.orm import Session
from app.models.user import User
from app.models.package import Package
from app.models.notification import Notification
from app.core.config import settings
from sqlalchemy.orm import Session
import logging
import json
import redis
from datetime import datetime

from app.core.config import settings

logger = logging.getLogger(__name__)

# Redis client for pub/sub
try:
    redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True)
except Exception as e:
    logger.error(f"Failed to connect to Redis: {e}")
    redis_client = None


class NotificationService:
    """Service for sending notifications"""
    
    @staticmethod
    async def notify_package_request_submitted(
        db: Session,
        user: User,
        package: Package,
        request_id: int
    ):
        """
        Notify Super Admins when a new package request is submitted
        
        Args:
            db: Database session
            user: User who submitted the request
            package: Package requested
            request_id: ID of the package request
        """
        try:
            # Get all Super Admins
            super_admins = db.query(User).filter(
                User.role == UserRole.SUPER_ADMIN,
                User.is_active == True
            ).all()
            
            if not super_admins:
                logger.warning("No Super Admins found to notify")
                return
            
            # Send email to each Super Admin
            for admin in super_admins:
                if admin.email:
                    subject = f"New Package Request: {package.display_name}"
                    body = f"""
Hello {admin.first_name or 'Admin'},

A new package request has been submitted:

User: {user.first_name} {user.last_name} ({user.email})
Package: {package.display_name}
Price: ${package.price_monthly}/month
Request ID: #{request_id}

Please review and approve/reject this request in the Super Admin dashboard.

Best regards,
Oyi Lead Generation Platform
                    """
                    
                    try:
                        await send_email(
                            to_email=admin.email,
                            subject=subject,
                            body=body
                        )
                        logger.info(f"Notified Super Admin {admin.email} about request #{request_id}")
                    except Exception as e:
                        logger.error(f"Failed to send email to {admin.email}: {str(e)}")
        
        except Exception as e:
            logger.error(f"Error in notify_package_request_submitted: {str(e)}")
    
    @staticmethod
    async def notify_package_request_approved(
        user: User,
        package: Package,
        approved_by: User
    ):
        """
        Notify user when their package request is approved
        
        Args:
            user: User whose request was approved
            package: Package that was approved
            approved_by: Super Admin who approved the request
        """
        try:
            if not user.email:
                logger.warning(f"User {user.id} has no email address")
                return
            
            subject = f"Package Request Approved: {package.display_name}"
            body = f"""Hello {user.first_name},

Your request for the {package.display_name} package has been approved!

Package: {package.display_name}
Price: ${package.price_monthly}/month
Features:
- {package.team_members_limit} team members
- {package.lead_generation_limit} leads per month
- {package.email_sending_limit} emails per month

Your account has been upgraded and you can now access all the features of this package.

If you have any questions, please contact our sales team at {settings.SALES_CONTACT_EMAIL}

Best regards,
Oyi Lead Generation Platform"""
            
            await send_email(
                to_email=user.email,
                subject=subject,
                body=body
            )
            logger.info(f"Notified user {user.email} about approved request")
        
        except Exception as e:
            logger.error(f"Error in notify_package_request_approved: {str(e)}")
    
    @staticmethod
    async def notify_package_request_rejected(
        user: User,
        package: Package,
        rejected_by: User,
        reason: Optional[str] = None
    ):
        """
        Notify user when their package request is rejected
        
        Args:
            user: User whose request was rejected
            package: Package that was requested
            rejected_by: Super Admin who rejected the request
            reason: Optional reason for rejection
        """
        try:
            if not user.email:
                logger.warning(f"User {user.id} has no email address")
                return
            
            subject = f"Package Request Update: {package.display_name}"
            body = f"""
Hello {user.first_name or 'User'},

Thank you for your interest in the {package.display_name} package.

Unfortunately, we are unable to approve your request at this time.
"""
            
            if reason:
                body += f"\nReason: {reason}\n"
            
            body += f"""

If you have any questions or would like to discuss this further, please contact our sales team at {settings.SALES_CONTACT_EMAIL}

Best regards,
Oyi Lead Generation Platform"""
            
            await send_email(
                to_email=user.email,
                subject=subject,
                body=body
            )
            logger.info(f"Notified user {user.email} about rejected request")
        
        except Exception as e:
            logger.error(f"Error in notify_package_request_rejected: {str(e)}")
    
    @staticmethod
    async def notify_team_member_invited(
        member_email: str,
        invited_by: User,
        organization_name: str,
        invitation_token: str
    ):
        """
        Notify user when they are invited to join a team
        
        Args:
            member_email: Email of the invited member
            invited_by: User who sent the invitation
            organization_name: Name of the organization
            invitation_token: Token for accepting invitation
        """
        try:
            subject = f"You've been invited to join {organization_name}"
            body = f"""
Hello,

{invited_by.first_name or invited_by.email} has invited you to join {organization_name} on the Oyi Lead Generation Platform.

Click the link below to accept the invitation and create your account:
[Invitation Link - Token: {invitation_token}]

If you have any questions, please contact {invited_by.email}

Best regards,
Oyi Lead Generation Platform
            """
            
            await send_email(
                to_email=member_email,
                subject=subject,
                body=body
            )
            logger.info(f"Sent invitation email to {member_email}")
        
        except Exception as e:
            logger.error(f"Error in notify_team_member_invited: {str(e)}")
    
    @staticmethod
    async def notify_quota_warning(
        user: User,
        quota_type: str,
        current_usage: int,
        limit: int,
        percentage: float
    ):
        """
        Notify user when they're approaching quota limits
        
        Args:
            user: User to notify
            quota_type: Type of quota (leads, emails, etc.)
            current_usage: Current usage
            limit: Maximum limit
            percentage: Percentage used
        """
        try:
            if not user.email:
                return
            
            subject = f"Quota Warning: {quota_type.title()} at {percentage:.0f}%"
            body = f"""
Hello {user.first_name or 'User'},

This is a friendly reminder that you're approaching your {quota_type} quota limit.

Current Usage: {current_usage:,} / {limit:,} ({percentage:.1f}%)

Consider upgrading your package to increase your limits and avoid service interruption.

View available packages: [Link to packages page]

Best regards,
Oyi Lead Generation Platform
            """
            
            await send_email(
                to_email=user.email,
                subject=subject,
                body=body
            )
            logger.info(f"Sent quota warning to {user.email}")
        
        except Exception as e:
            logger.error(f"Error in notify_quota_warning: {str(e)}")
    
    # ========== Real-time WebSocket Notifications ==========
    
    @staticmethod
    def publish_notification(user_id: int, notification: Dict[str, Any]):
        """
        Publish notification to Redis pub/sub channel
        
        Args:
            user_id: Target user ID
            notification: Notification data
        """
        if not redis_client:
            logger.warning("Redis not available, skipping notification publish")
            return
        
        try:
            channel = f"notifications:user:{user_id}"
            message = json.dumps(notification)
            redis_client.publish(channel, message)
            logger.debug(f"Published notification to {channel}")
        except Exception as e:
            logger.error(f"Error publishing notification: {e}")
    
    @staticmethod
    async def send_realtime_notification(
        user_id: int,
        notification_type: str,
        title: str,
        message: str,
        data: Dict[str, Any] = None,
        priority: str = "normal",
        db: Session = None,
        check_preferences: bool = True
    ):
        """
        Send real-time notification via WebSocket
        
        Args:
            user_id: Target user ID
            notification_type: Type (email_sent, response_received, meeting_scheduled, etc.)
            title: Notification title
            message: Notification message
            data: Additional data
            priority: Priority level (low, normal, high, urgent)
            db: Database session (optional, for checking preferences)
            check_preferences: Whether to check user notification preferences
        """
        # Check user preferences if db session provided
        if check_preferences and db:
            user = db.query(User).filter(User.id == user_id).first()
            if user:
                # Map notification types to preference fields
                preference_map = {
                    "email_sent": "campaign_notifications",
                    "campaign_completed": "campaign_notifications",
                    "response_received": "response_notifications",
                    "meeting_scheduled": "meeting_notifications",
                    "meeting_canceled": "meeting_notifications",
                    "leads_scraped": "lead_notifications",
                }
                
                # Get the preference field for this notification type
                pref_field = preference_map.get(notification_type)
                if pref_field:
                    # Check if user has this notification type enabled
                    if not getattr(user, pref_field, True):
                        logger.debug(f"Notification skipped: user {user_id} has {pref_field} disabled")
                        return
                
                # Check global email notifications setting
                if not getattr(user, "email_notifications", True):
                    logger.debug(f"Notification skipped: user {user_id} has email_notifications disabled")
                    return
        
        notification = {
            "type": "notification",
            "notification_type": notification_type,
            "title": title,
            "message": message,
            "priority": priority,
            "data": data or {},
            "timestamp": datetime.utcnow().isoformat(),
            "read": False
        }
        
        # Publish to Redis (WebSocket server will pick it up)
        NotificationService.publish_notification(user_id, notification)
        
        logger.info(f"Real-time notification sent: user_id={user_id}, type={notification_type}")
    
    @staticmethod
    async def notify_email_sent(user_id: int, campaign_id: int, lead_name: str, count: int = 1):
        """Notify user when emails are sent"""
        await NotificationService.send_realtime_notification(
            user_id=user_id,
            notification_type="email_sent",
            title="Emails Sent",
            message=f"{count} email(s) sent successfully" if count > 1 else f"Email sent to {lead_name}",
            data={"campaign_id": campaign_id, "count": count},
            priority="low"
        )
    
    @staticmethod
    async def notify_email_response(user_id: int, lead_name: str, sentiment: str, intent: str):
        """Notify user when email response is received"""
        await NotificationService.send_realtime_notification(
            user_id=user_id,
            notification_type="response_received",
            title="New Email Response",
            message=f"{lead_name} responded: {sentiment.title()} - {intent.replace('_', ' ').title()}",
            data={"lead_name": lead_name, "sentiment": sentiment, "intent": intent},
            priority="high" if intent == "interested" else "normal"
        )
    
    @staticmethod
    async def notify_meeting_scheduled(user_id: int, lead_name: str, meeting_time: str):
        """Notify user when meeting is scheduled"""
        await NotificationService.send_realtime_notification(
            user_id=user_id,
            notification_type="meeting_scheduled",
            title="Meeting Scheduled",
            message=f"{lead_name} scheduled a meeting for {meeting_time}",
            data={"lead_name": lead_name, "meeting_time": meeting_time},
            priority="high"
        )
    
    @staticmethod
    async def notify_meeting_canceled(user_id: int, lead_name: str):
        """Notify user when meeting is canceled"""
        await NotificationService.send_realtime_notification(
            user_id=user_id,
            notification_type="meeting_canceled",
            title="Meeting Canceled",
            message=f"{lead_name} canceled their meeting",
            data={"lead_name": lead_name},
            priority="normal"
        )
    
    @staticmethod
    async def notify_campaign_completed(user_id: int, campaign_name: str, stats: Dict[str, int], db: Session = None):
        """Notify user when campaign completes"""
        await NotificationService.send_realtime_notification(
            user_id=user_id,
            notification_type="campaign_completed",
            title="Campaign Completed",
            message=f"{campaign_name} completed: {stats.get('sent', 0)} sent, {stats.get('opened', 0)} opened",
            data={"campaign_name": campaign_name, "stats": stats},
            priority="normal",
            db=db
        )
    
    @staticmethod
    async def notify_lead_scraped(user_id: int, source: str, count: int, db: Session = None):
        """Notify user when leads are scraped"""
        await NotificationService.send_realtime_notification(
            user_id=user_id,
            notification_type="leads_scraped",
            title="Leads Scraped",
            message=f"{count} new leads scraped from {source}",
            data={"source": source, "count": count},
            priority="low",
            db=db
        )
    
    @staticmethod
    async def notify_error(user_id: int, error_type: str, error_message: str):
        """Notify user of errors"""
        await NotificationService.send_realtime_notification(
            user_id=user_id,
            notification_type="error",
            title="Error Occurred",
            message=f"{error_type}: {error_message}",
            data={"error_type": error_type, "error_message": error_message},
            priority="urgent"
        )

"""
Package Request Workflow Service
Complete workflow for package requests
"""

from datetime import datetime, timezone
from typing import Optional
from sqlalchemy.orm import Session
from sqlalchemy import and_
from app.models.user import User
from app.models.package import Package
from app.models.package_request import PackageRequest, RequestStatus
from app.models.package_request_audit import PackageRequestAuditLog
from app.models.notification import Notification
from app.services.token_service import TokenService
from app.services.enhanced_email_service import EnhancedEmailService
import logging

logger = logging.getLogger(__name__)


class PackageRequestWorkflowService:
    """Service for managing package request workflow"""
    
    @staticmethod
    def create_request(
        db: Session,
        user_id: int,
        package_id: int,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> dict:
        """Create new package request with notifications"""
        try:
            # Get user and package
            user = db.query(User).filter(User.id == user_id).first()
            package = db.query(Package).filter(
                Package.id == package_id,
                Package.is_active == True
            ).first()
            
            if not user or not package:
                return {"success": False, "error": "User or package not found"}
            
            # Check existing requests
            existing = db.query(PackageRequest).filter(
                and_(
                    PackageRequest.user_id == user_id,
                    PackageRequest.package_id == package_id,
                    PackageRequest.status.in_([RequestStatus.PENDING, RequestStatus.APPROVED])
                )
            ).first()
            
            if existing:
                return {"success": False, "error": "Request already exists"}
            
            # Generate token
            token, expires = TokenService.generate_approval_token(0)
            
            # Create request
            request = PackageRequest(
                user_id=user_id,
                package_id=package_id,
                status=RequestStatus.PENDING,
                approval_token=token,
                token_expires_at=expires,
                request_ip=ip_address,
                request_user_agent=user_agent
            )
            
            db.add(request)
            db.flush()
            
            # Update token with real ID
            token, expires = TokenService.generate_approval_token(request.id)
            request.approval_token = token
            request.token_expires_at = expires
            db.commit()
            db.refresh(request)
            
            # Audit log
            audit = PackageRequestAuditLog(
                request_id=request.id,
                action="created",
                performed_by=user_id,
                details={"package": package.display_name},
                ip_address=ip_address,
                user_agent=user_agent
            )
            db.add(audit)
            db.commit()
            
            # Send notifications
            PackageRequestWorkflowService._send_user_ack(db, request, user, package)
            PackageRequestWorkflowService._notify_admins(db, request, user, package)
            
            return {"success": True, "request_id": request.id}
            
        except Exception as e:
            db.rollback()
            logger.error(f"Error: {e}")
            return {"success": False, "error": str(e)}
    
    @staticmethod
    def _send_user_ack(db: Session, request: PackageRequest, user: User, package: Package):
        """Send user acknowledgment"""
        subject = "We received your package request"
        body = f"Hello {user.first_name},\n\nYour request for {package.display_name} is being processed.\nRequest ID: #{request.id}\n\nBest regards,\nOyi Sales"
        
        EnhancedEmailService.queue_email(
            db=db,
            to_email=user.email,
            subject=subject,
            body=body,
            use_system_smtp=True,
            priority=1
        )
        
        request.user_notified_at = datetime.now(timezone.utc)
        db.commit()
    
    @staticmethod
    def _notify_admins(db: Session, request: PackageRequest, user: User, package: Package):
        """Notify Super Admins"""
        admins = db.query(User).filter(
            User.role == "super_admin",
            User.is_active == True
        ).all()
        
        base_url = "http://localhost:3000"
        approve_url = f"{base_url}/confirm-action/{request.id}/approve/{request.approval_token}"
        
        for admin in admins:
            # In-app notification
            notif = Notification(
                user_id=admin.id,
                type="package_request_new",
                title=f"New Request from {user.first_name}",
                message=f"{user.email} requested {package.display_name}",
                related_type="package_request",
                related_id=request.id
            )
            db.add(notif)
            
            # Email
            subject = f"[ACTION] Package Request from {user.first_name}"
            body = f"New request:\nUser: {user.email}\nPackage: {package.display_name}\n\nApprove: {approve_url}"
            
            # Queue with admin's SMTP if configured
            if admin.smtp_host:
                EnhancedEmailService.queue_email(
                    db=db,
                    to_email=admin.email,
                    subject=subject,
                    body=body,
                    smtp_user_id=admin.id,
                    priority=2
                )
        
        db.commit()
        request.admins_notified_at = datetime.now(timezone.utc)
        db.commit()

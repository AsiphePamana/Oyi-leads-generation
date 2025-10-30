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
from app.core.config import settings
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
        """Send user acknowledgment IMMEDIATELY with professional HTML template"""
        from app.templates.package_request_emails import user_acknowledgment_html
        
        subject = "Package Request Received - OYI Drive"
        
        # Generate beautiful HTML email
        html_body = user_acknowledgment_html(
            user_name=user.first_name or "User",
            package_name=package.display_name,
            price=package.price_monthly,
            request_id=request.id,
            timestamp=request.requested_at.strftime("%Y-%m-%d at %H:%M:%S")
        )
        
        # Send IMMEDIATELY (synchronous) - critical notification
        success = EnhancedEmailService.send_with_system_smtp(
            to_email=user.email,
            subject=subject,
            body="Your package request has been received and is being reviewed.",
            html_body=html_body
        )
        
        if success:
            request.user_notified_at = datetime.now(timezone.utc)
            db.commit()
            logger.info(f"✅ Acknowledgment email sent IMMEDIATELY to: {user.email}")
        else:
            logger.error(f"❌ Failed to send acknowledgment email to: {user.email}")
    
    @staticmethod
    def _notify_admins(db: Session, request: PackageRequest, user: User, package: Package):
        """Notify Super Admins - Send email to ALL active super admins using system SMTP"""
        from app.templates.package_request_emails import admin_notification_html
        
        admins = db.query(User).filter(
            User.role == "super_admin",
            User.is_active == True
        ).all()
        
        # Generate action URLs
        approve_url = f"{settings.FRONTEND_URL}/super-admin/package-requests/{request.id}/approve/{request.approval_token}"
        decline_url = f"{settings.FRONTEND_URL}/super-admin/package-requests/{request.id}/decline/{request.approval_token}"
        dashboard_url = f"{settings.FRONTEND_URL}/super-admin/package-requests"
        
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
            
            # Email notification with HTML template
            subject = f"[ACTION REQUIRED] New Package Request from {user.first_name} {user.last_name or ''}"
            
            # Generate beautiful HTML email
            html_body = admin_notification_html(
                admin_name=admin.first_name or "Admin",
                user_name=f"{user.first_name} {user.last_name or ''}".strip(),
                user_email=user.email,
                company=user.company_name or "Not provided",
                package_name=package.display_name,
                price=package.price_monthly,
                request_id=request.id,
                timestamp=request.requested_at.strftime("%Y-%m-%d %H:%M:%S"),
                approve_url=approve_url,
                decline_url=decline_url,
                dashboard_url=dashboard_url
            )
            
            # Send IMMEDIATELY (synchronous) - critical business notification
            # This ensures ALL super admins get notified regardless of personal SMTP config
            success = EnhancedEmailService.send_with_system_smtp(
                to_email=admin.email,
                subject=subject,
                body=f"New package request from {user.email} for {package.display_name}",
                html_body=html_body
            )
            
            if success:
                logger.info(f"✅ Package request notification sent IMMEDIATELY to: {admin.email}")
            else:
                logger.error(f"❌ Failed to send notification to super admin: {admin.email}")
        
        db.commit()
        request.admins_notified_at = datetime.now(timezone.utc)
        db.commit()
        
        logger.info(f"✅ Notified {len(admins)} super admin(s) about package request #{request.id}")
    
    @staticmethod
    def approve_request(
        db: Session,
        request_id: int,
        approver_id: int,
        token: str,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> dict:
        """Approve package request with concurrency control"""
        try:
            is_valid, message = TokenService.validate_token(token, request_id)
            if not is_valid:
                return {"success": False, "error": f"Invalid token: {message}"}
            
            request = db.query(PackageRequest).filter(
                PackageRequest.id == request_id
            ).with_for_update().first()
            
            if not request:
                return {"success": False, "error": "Request not found"}
            
            if request.status != RequestStatus.PENDING:
                existing_reviewer = db.query(User).filter(User.id == request.reviewed_by).first()
                return {
                    "success": False,
                    "error": f"Request already {request.status.value}",
                    "reviewed_by": existing_reviewer.email if existing_reviewer else "Unknown"
                }
            
            approver = db.query(User).filter(User.id == approver_id).first()
            user = db.query(User).filter(User.id == request.user_id).first()
            package = db.query(Package).filter(Package.id == request.package_id).first()
            
            if not all([approver, user, package]):
                return {"success": False, "error": "Required data not found"}
            
            request.status = RequestStatus.APPROVED
            request.reviewed_by = approver_id
            request.reviewed_at = datetime.now(timezone.utc)
            request.approved_ip = ip_address
            request.approved_user_agent = user_agent
            request.approver_smtp_used = approver.email
            db.commit()
            
            audit = PackageRequestAuditLog(
                request_id=request_id,
                action="approved",
                performed_by=approver_id,
                details={"approver": approver.email, "package": package.display_name},
                ip_address=ip_address,
                user_agent=user_agent
            )
            db.add(audit)
            db.commit()
            
            logger.info(f" Request #{request_id} approved by {approver.email}")
            
            PackageRequestWorkflowService._send_approval_email(db, request, user, package, approver)
            PackageRequestWorkflowService._notify_other_admins_approved(db, request, approver, user, package)
            
            return {"success": True, "message": "Request approved successfully", "request_id": request_id}
            
        except Exception as e:
            db.rollback()
            logger.error(f"Error approving request: {e}")
            return {"success": False, "error": str(e)}
    
    @staticmethod
    def decline_request(
        db: Session,
        request_id: int,
        decliner_id: int,
        token: str,
        reason: Optional[str] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> dict:
        """Decline package request"""
        try:
            is_valid, message = TokenService.validate_token(token, request_id)
            if not is_valid:
                return {"success": False, "error": f"Invalid token: {message}"}
            
            request = db.query(PackageRequest).filter(
                PackageRequest.id == request_id
            ).with_for_update().first()
            
            if not request:
                return {"success": False, "error": "Request not found"}
            
            if request.status != RequestStatus.PENDING:
                return {"success": False, "error": f"Request already {request.status.value}"}
            
            decliner = db.query(User).filter(User.id == decliner_id).first()
            user = db.query(User).filter(User.id == request.user_id).first()
            package = db.query(Package).filter(Package.id == request.package_id).first()
            
            if not all([decliner, user, package]):
                return {"success": False, "error": "Required data not found"}
            
            request.status = RequestStatus.REJECTED
            request.reviewed_by = decliner_id
            request.reviewed_at = datetime.now(timezone.utc)
            request.rejection_reason = reason
            request.approved_ip = ip_address
            request.approved_user_agent = user_agent
            db.commit()
            
            audit = PackageRequestAuditLog(
                request_id=request_id,
                action="declined",
                performed_by=decliner_id,
                details={"decliner": decliner.email, "reason": reason},
                ip_address=ip_address,
                user_agent=user_agent
            )
            db.add(audit)
            db.commit()
            
            logger.info(f" Request #{request_id} declined by {decliner.email}")
            
            PackageRequestWorkflowService._send_decline_email(db, request, user, package, reason)
            PackageRequestWorkflowService._notify_other_admins_declined(db, request, decliner, user, package)
            
            return {"success": True, "message": "Request declined", "request_id": request_id}
            
        except Exception as e:
            db.rollback()
            logger.error(f"Error declining request: {e}")
            return {"success": False, "error": str(e)}
    
    @staticmethod
    def _send_approval_email(db: Session, request: PackageRequest, user: User, package: Package, approver: User):
        """Send approval confirmation to user"""
        subject = f"Your {package.display_name} request is approved! "
        body = f"Hello {user.first_name},\n\nYour request for {package.display_name} has been approved by {approver.first_name}.\n\nBest regards,\n{approver.first_name}"
        EnhancedEmailService.queue_email(db=db, to_email=user.email, subject=subject, body=body, smtp_user_id=approver.id, priority=1)
    
    @staticmethod
    def _send_decline_email(db: Session, request: PackageRequest, user: User, package: Package, reason: Optional[str]):
        """Send decline notification to user"""
        subject = f"Package Request Update: {package.display_name}"
        body = f"Hello {user.first_name},\n\nYour request for {package.display_name} was declined.\n"
        if reason:
            body += f"\nReason: {reason}\n"
        body += f"\nContact {settings.SALES_CONTACT_EMAIL} for more information.\n\nBest regards,\nOyi Sales"
        EnhancedEmailService.queue_email(db=db, to_email=user.email, subject=subject, body=body, use_system_smtp=True, priority=2)
    
    @staticmethod
    def _notify_other_admins_approved(db: Session, request: PackageRequest, approver: User, user: User, package: Package):
        """Notify other admins that request was approved"""
        admins = db.query(User).filter(User.role == "super_admin", User.is_active == True, User.id != approver.id).all()
        for admin in admins:
            subject = f"Package request #{request.id} was approved"
            body = f"FYI: Request from {user.email} for {package.display_name} was approved by {approver.email}.\n\nNo action needed."
            EnhancedEmailService.queue_email(db=db, to_email=admin.email, subject=subject, body=body, use_system_smtp=True, priority=5)
    
    @staticmethod
    def _notify_other_admins_declined(db: Session, request: PackageRequest, decliner: User, user: User, package: Package):
        """Notify other admins that request was declined"""
        admins = db.query(User).filter(User.role == "super_admin", User.is_active == True, User.id != decliner.id).all()
        for admin in admins:
            subject = f"Package request #{request.id} was declined"
            body = f"FYI: Request from {user.email} for {package.display_name} was declined by {decliner.email}."
            EnhancedEmailService.queue_email(db=db, to_email=admin.email, subject=subject, body=body, use_system_smtp=True, priority=5)

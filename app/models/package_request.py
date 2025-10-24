"""
Package Request Model
Users request access to packages, Super Admin approves/rejects
Enhanced with token-based approval, audit tracking, and notifications
"""

from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base
import enum


class RequestStatus(str, enum.Enum):
    """Package request status"""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class PackageRequest(Base):
    """Package access request model"""
    __tablename__ = "package_requests"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    package_id = Column(Integer, ForeignKey("packages.id"), nullable=False)
    
    # Request status
    status = Column(SQLEnum(RequestStatus, values_callable=lambda x: [e.value for e in x]), default=RequestStatus.PENDING, nullable=False)
    
    # Timestamps
    requested_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    reviewed_at = Column(DateTime(timezone=True), nullable=True)
    reviewed_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    
    # Token-based approval (NEW)
    approval_token = Column(String(255), unique=True, nullable=True, index=True)  # Secure token for email approve/decline
    token_expires_at = Column(DateTime(timezone=True), nullable=True)  # Token expiry (72 hours default)
    
    # Audit trail (NEW)
    request_ip = Column(String(45), nullable=True)  # IP address when request was created
    request_user_agent = Column(String(500), nullable=True)  # User agent when created
    approved_ip = Column(String(45), nullable=True)  # IP address when approved/declined
    approved_user_agent = Column(String(500), nullable=True)  # User agent when approved/declined
    approver_smtp_used = Column(String(255), nullable=True)  # Which admin's SMTP was used for approval email
    
    # Rejection details (NEW)
    rejection_reason = Column(Text, nullable=True)  # Reason for rejection (if declined)
    
    # Notification tracking (NEW)
    user_notified_at = Column(DateTime(timezone=True), nullable=True)  # When user was notified (acknowledgment)
    admins_notified_at = Column(DateTime(timezone=True), nullable=True)  # When admins were notified
    
    # Relationships
    user = relationship("User", foreign_keys=[user_id], backref="package_requests")
    package = relationship("Package", backref="requests")
    reviewer = relationship("User", foreign_keys=[reviewed_by])
    
    def to_dict(self, include_user=True, include_package=True):
        """Convert to dictionary"""
        result = {
            "id": self.id,
            "user_id": self.user_id,
            "package_id": self.package_id,
            "status": self.status.value if isinstance(self.status, RequestStatus) else self.status,
            "requested_at": self.requested_at.isoformat() if self.requested_at else None,
            "reviewed_at": self.reviewed_at.isoformat() if self.reviewed_at else None,
            "reviewed_by": self.reviewed_by
        }
        
        if include_user and self.user:
            result["user"] = {
                "id": self.user.id,
                "email": self.user.email,
                "first_name": self.user.first_name,
                "last_name": self.user.last_name
            }
        
        if include_package and self.package:
            result["package"] = {
                "id": self.package.id,
                "name": self.package.name,
                "display_name": self.package.display_name,
                "price_monthly": self.package.price_monthly,
                "price_yearly": self.package.price_yearly
            }
        
        return result

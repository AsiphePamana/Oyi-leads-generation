"""
Package Request Audit Log Model
Track all actions on package requests for compliance and debugging
"""

from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class PackageRequestAuditLog(Base):
    """Audit log for package request actions"""
    __tablename__ = "package_request_audit_log"
    
    id = Column(Integer, primary_key=True, index=True)
    request_id = Column(Integer, ForeignKey("package_requests.id"), nullable=False, index=True)
    
    # Action details
    action = Column(String(50), nullable=False, index=True)  # 'created', 'notified', 'approved', 'declined', 'expired'
    performed_by = Column(Integer, ForeignKey("users.id"), nullable=True)  # Who performed the action (null for system actions)
    
    # Context and metadata
    details = Column(JSON, nullable=True)  # Additional metadata as JSON
    ip_address = Column(String(45), nullable=True)  # IPv4 or IPv6
    user_agent = Column(String(500), nullable=True)  # Browser/client info
    
    # Timestamp
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    # Relationships
    package_request = relationship("PackageRequest", backref="audit_logs")
    user = relationship("User", foreign_keys=[performed_by])
    
    def to_dict(self):
        """Convert to dictionary"""
        result = {
            "id": self.id,
            "request_id": self.request_id,
            "action": self.action,
            "performed_by": self.performed_by,
            "details": self.details,
            "ip_address": self.ip_address,
            "user_agent": self.user_agent,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }
        
        # Include user info if available
        if self.user:
            result["performed_by_user"] = {
                "id": self.user.id,
                "email": self.user.email,
                "first_name": self.user.first_name,
                "last_name": self.user.last_name
            }
        
        return result

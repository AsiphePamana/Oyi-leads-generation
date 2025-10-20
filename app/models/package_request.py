"""
Package Request Model
Users request access to packages, Super Admin approves/rejects
"""

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Enum as SQLEnum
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

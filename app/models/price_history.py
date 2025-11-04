"""
Price History Model
Tracks all price changes for packages to maintain historical records
"""

from sqlalchemy import Column, Integer, Float, String, DateTime, ForeignKey, JSON, Text
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base
from datetime import datetime, timezone

class PriceHistory(Base):
    """Track price changes for packages"""
    __tablename__ = "price_history"
    
    id = Column(Integer, primary_key=True, index=True)
    package_id = Column(Integer, ForeignKey("packages.id", ondelete="CASCADE"), nullable=False)
    
    # Old prices
    old_price_monthly = Column(Float, nullable=True)
    old_price_yearly = Column(Float, nullable=True)
    
    # New prices
    new_price_monthly = Column(Float, nullable=False)
    new_price_yearly = Column(Float, nullable=False)
    
    # Change details
    changed_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    change_reason = Column(Text, nullable=True)
    change_type = Column(String(50), nullable=False)  # 'created', 'updated', 'promotion', 'correction'
    
    # Additional changes (JSON for flexibility)
    other_changes = Column(JSON, nullable=True)  # Store other field changes
    
    # Metadata
    effective_date = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    package = relationship("Package", back_populates="price_history")
    changed_by_user = relationship("User", foreign_keys=[changed_by])
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            "id": self.id,
            "package_id": self.package_id,
            "old_price_monthly": self.old_price_monthly,
            "old_price_yearly": self.old_price_yearly,
            "new_price_monthly": self.new_price_monthly,
            "new_price_yearly": self.new_price_yearly,
            "changed_by": self.changed_by,
            "change_reason": self.change_reason,
            "change_type": self.change_type,
            "other_changes": self.other_changes,
            "effective_date": self.effective_date.isoformat() if self.effective_date else None,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }

"""
Email Queue Model
Queue-based email sending with retry logic
"""

from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class EmailQueue(Base):
    """Email queue for async email sending with retry logic"""
    __tablename__ = "email_queue"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Email details
    to_email = Column(String(255), nullable=False, index=True)
    subject = Column(String(500), nullable=False)
    body = Column(Text, nullable=False)  # Plain text body
    html_body = Column(Text, nullable=True)  # HTML body (optional)
    
    # SMTP configuration
    smtp_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)  # Use specific user's SMTP
    use_system_smtp = Column(Boolean, default=False, nullable=False)  # Use system SMTP instead
    
    # Status tracking
    status = Column(String(20), default="pending", nullable=False, index=True)  # pending, sent, failed, retrying
    attempts = Column(Integer, default=0, nullable=False)
    max_attempts = Column(Integer, default=3, nullable=False)
    last_error = Column(Text, nullable=True)
    
    # Priority (lower number = higher priority)
    priority = Column(Integer, default=5, nullable=False, index=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    scheduled_for = Column(DateTime(timezone=True), nullable=True, index=True)  # When to send (for delayed sending)
    sent_at = Column(DateTime(timezone=True), nullable=True)
    next_retry_at = Column(DateTime(timezone=True), nullable=True, index=True)  # When to retry if failed
    
    # Relationships
    smtp_user = relationship("User", foreign_keys=[smtp_user_id])
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            "id": self.id,
            "to_email": self.to_email,
            "subject": self.subject,
            "smtp_user_id": self.smtp_user_id,
            "use_system_smtp": self.use_system_smtp,
            "status": self.status,
            "attempts": self.attempts,
            "max_attempts": self.max_attempts,
            "last_error": self.last_error,
            "priority": self.priority,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "scheduled_for": self.scheduled_for.isoformat() if self.scheduled_for else None,
            "sent_at": self.sent_at.isoformat() if self.sent_at else None,
            "next_retry_at": self.next_retry_at.isoformat() if self.next_retry_at else None
        }

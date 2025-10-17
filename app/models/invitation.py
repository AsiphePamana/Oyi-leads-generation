from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Enum, Text, JSON
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base
import enum
import uuid

class InvitationType(str, enum.Enum):
    ORGANIZATION = "organization"
    TEAM = "team"
    SUPER_ADMIN = "super_admin"

class InvitationStatus(str, enum.Enum):
    PENDING = "pending"
    ACCEPTED = "accepted"
    DECLINED = "declined"
    EXPIRED = "expired"
    CANCELLED = "cancelled"

class Invitation(Base):
    __tablename__ = "invitations"

    id = Column(Integer, primary_key=True, index=True)
    token = Column(String(255), unique=True, index=True, nullable=False)
    email = Column(String(255), nullable=False, index=True)
    invitation_type = Column(Enum(InvitationType, values_callable=lambda x: [e.value for e in x]), nullable=False)
    status = Column(Enum(InvitationStatus, values_callable=lambda x: [e.value for e in x]), default=InvitationStatus.PENDING, nullable=False)
    
    # Who sent the invitation
    invited_by_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # What they're being invited to
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=True)
    team_id = Column(Integer, ForeignKey("teams.id"), nullable=True)
    
    # Role they'll get when they accept
    organization_role = Column(String(50), nullable=True)  # Will store OrganizationRole value
    team_role = Column(String(50), nullable=True)  # Will store TeamRole value
    
    # Optional message
    message = Column(Text, nullable=True)
    
    # Additional data (for Super Admin invites, etc.)
    extra_data = Column(JSON, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    expires_at = Column(DateTime(timezone=True), nullable=False)
    accepted_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    invited_by = relationship("User", foreign_keys=[invited_by_id])
    organization = relationship("Organization", foreign_keys=[organization_id])
    team = relationship("Team", foreign_keys=[team_id])
    
    def __repr__(self):
        return f"<Invitation(id={self.id}, email='{self.email}', type='{self.invitation_type}', status='{self.status}')>"
    
    @classmethod
    def generate_token(cls):
        """Generate a unique invitation token"""
        return str(uuid.uuid4())

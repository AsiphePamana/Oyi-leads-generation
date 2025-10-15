#!/usr/bin/env python3
"""Initialize database tables"""
from app.core.database import Base, engine
from app.models.user import User
from app.models.organization import Organization
from app.models.lead import Lead
from app.models.campaign import Campaign
from app.models.email_template import EmailTemplate
from app.models.email_send import EmailSend
from app.models.email_event import EmailEvent
from app.models.associations import UserOrganization
from app.models.team import Team
from app.models.lead_note import LeadNote
from app.models.lead_source import LeadSource

print("Creating database tables...")
Base.metadata.create_all(bind=engine)
print("Database tables created successfully!")

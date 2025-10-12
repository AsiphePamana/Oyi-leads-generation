from fastapi import APIRouter
from app.api.v1 import (
    auth, organizations, teams, users, invitations, leads, lead_sources, 
    lead_notes, import_leads, analytics, email_templates, campaigns, email_tracking, email_config, lead_scraping
)

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(organizations.router, prefix="/organizations", tags=["organizations"])
api_router.include_router(teams.router, prefix="/teams", tags=["teams"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(invitations.router, prefix="/invitations", tags=["invitations"])
api_router.include_router(leads.router, prefix="/leads", tags=["leads"])
api_router.include_router(lead_sources.router, prefix="/lead-sources", tags=["lead-sources"])
api_router.include_router(lead_notes.router, prefix="/lead-notes", tags=["lead-notes"])
api_router.include_router(import_leads.router, prefix="/import", tags=["import"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["analytics"])

# Email Campaign System
api_router.include_router(email_templates.router, prefix="/email-templates", tags=["email-templates"])
api_router.include_router(campaigns.router, prefix="/campaigns", tags=["campaigns"])
api_router.include_router(email_tracking.router, prefix="/email", tags=["email-tracking"])
api_router.include_router(email_config.router, prefix="/email-config", tags=["email-config"])

# AI & Lead Scraping
api_router.include_router(lead_scraping.router, prefix="/lead-scraping", tags=["lead-scraping"])

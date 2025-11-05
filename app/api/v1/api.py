from fastapi import APIRouter
from app.api.v1 import (
    auth, organizations, teams, users, invitations, leads, lead_sources, 
    lead_notes, import_leads, analytics, email_templates, campaigns, email_tracking, email_config, lead_scraping, ai, followups, meetings, admin, super_admin, lead_generation, packages, api_usage, trials, super_admin_invites, team_management, package_requests, settings, lead_scraping_v2, ai_emails, websocket, contact, setup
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
api_router.include_router(email_tracking.router, prefix="/email-tracking", tags=["email-tracking"])
api_router.include_router(email_config.router, prefix="/email-config", tags=["email-config"])
api_router.include_router(followups.router, prefix="/followups", tags=["followups"])

# AI & Lead Scraping
api_router.include_router(ai.router, prefix="/ai", tags=["ai"])
api_router.include_router(lead_scraping.router, prefix="/lead-scraping", tags=["lead-scraping"])
api_router.include_router(lead_generation.router, prefix="/lead-generation", tags=["lead-generation"])

# Meeting Scheduling
api_router.include_router(meetings.router, prefix="/meetings", tags=["meetings"])

# Admin & Super Admin
api_router.include_router(admin.router, prefix="/admin", tags=["admin"])
api_router.include_router(super_admin.router, prefix="/super-admin", tags=["super-admin"])
# NOTE: packages.router removed - super_admin.router already includes package endpoints
# api_router.include_router(packages.router, prefix="/super-admin", tags=["packages"])
api_router.include_router(api_usage.router, prefix="/super-admin", tags=["api-usage"])
api_router.include_router(trials.router, prefix="/super-admin", tags=["trials"])
api_router.include_router(super_admin_invites.router, prefix="/super-admin", tags=["super-admin-invites"])

# Team Management
api_router.include_router(team_management.router, prefix="/team", tags=["team-management"])

# Package Requests (User & Super Admin)
api_router.include_router(package_requests.router, tags=["package-requests"])

# User Settings
api_router.include_router(settings.router, tags=["settings"])

# Lead Scraping v2 (Google Places + Enrichment)
api_router.include_router(lead_scraping_v2.router, tags=["lead-scraping-v2"])

# AI Email Generation
api_router.include_router(ai_emails.router, tags=["ai-emails"])

# WebSocket for Real-time Notifications
api_router.include_router(websocket.router, tags=["websocket"])

# Contact & Sales Inquiries
api_router.include_router(contact.router, prefix="/contact", tags=["contact"])

# Setup (One-time super admin creation)
api_router.include_router(setup.router, prefix="/setup", tags=["setup"])

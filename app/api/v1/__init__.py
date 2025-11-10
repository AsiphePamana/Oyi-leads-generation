from fastapi import APIRouter
from .auth import router as auth_router
from .users import router as users_router
from .organizations import router as organizations_router
from .teams import router as teams_router
from .invitations import router as invitations_router
from .leads import router as leads_router
from .lead_sources import router as lead_sources_router
from .lead_notes import router as lead_notes_router
from .campaigns import router as campaigns_router
from .email_templates import router as email_templates_router
from .admin_quotas import router as admin_quotas_router
from .super_admin import router as super_admin_router
from .websocket import router as websocket_router
from .notifications import router as notifications_router
from .package_requests import router as package_requests_router

api_router = APIRouter()

api_router.include_router(auth_router, prefix="/auth", tags=["authentication"])
api_router.include_router(users_router, prefix="/users", tags=["users"])
api_router.include_router(organizations_router, prefix="/organizations", tags=["organizations"])
api_router.include_router(teams_router, prefix="/teams", tags=["teams"])
api_router.include_router(invitations_router, prefix="/invitations", tags=["invitations"])
api_router.include_router(leads_router, prefix="/leads", tags=["leads"])
api_router.include_router(lead_sources_router, prefix="/lead-sources", tags=["lead-sources"])
api_router.include_router(lead_notes_router, prefix="/lead-notes", tags=["lead-notes"])
api_router.include_router(campaigns_router, prefix="/campaigns", tags=["campaigns"])
api_router.include_router(email_templates_router, prefix="/templates", tags=["templates"])
api_router.include_router(admin_quotas_router, prefix="/admin", tags=["admin-quotas"])
api_router.include_router(super_admin_router, prefix="/super-admin", tags=["super-admin"])
api_router.include_router(websocket_router, tags=["websocket"])
api_router.include_router(notifications_router, tags=["notifications"])
api_router.include_router(package_requests_router, tags=["package-requests"])
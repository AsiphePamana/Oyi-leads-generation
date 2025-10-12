# Email Campaign Schemas
from .email_template import (
    EmailTemplateBase, EmailTemplateCreate, EmailTemplateUpdate, 
    EmailTemplateResponse, EmailTemplateList, EmailTemplateVariables
)
from .campaign import (
    CampaignBase, CampaignCreate, CampaignUpdate, CampaignResponse,
    CampaignList, CampaignStats, CampaignPreview, CampaignAction
)
from .email_send import (
    EmailSendBase, EmailSendCreate, EmailSendUpdate, EmailSendResponse,
    EmailSendList, EmailSendStats, EmailTrackingEvent
)

__all__ = [
    # Email Templates
    "EmailTemplateBase", "EmailTemplateCreate", "EmailTemplateUpdate",
    "EmailTemplateResponse", "EmailTemplateList", "EmailTemplateVariables",
    
    # Campaigns
    "CampaignBase", "CampaignCreate", "CampaignUpdate", "CampaignResponse",
    "CampaignList", "CampaignStats", "CampaignPreview", "CampaignAction",
    
    # Email Sends
    "EmailSendBase", "EmailSendCreate", "EmailSendUpdate", "EmailSendResponse",
    "EmailSendList", "EmailSendStats", "EmailTrackingEvent"
]
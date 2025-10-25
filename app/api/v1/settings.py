"""
User Settings API
Manage user profile, SMTP configuration, and preferences
"""

from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
from pydantic import BaseModel, EmailStr
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.core.encryption import encrypt_password

router = APIRouter()


class SMTPConfig(BaseModel):
    """SMTP and IMAP configuration"""
    smtp_host: str
    smtp_port: int
    smtp_username: str
    smtp_password: Optional[str] = None  # Optional - don't update if not provided
    smtp_use_tls: bool = True
    smtp_use_ssl: bool = False
    email_from_name: str
    email_from_address: EmailStr
    email_signature: Optional[str] = None
    # IMAP Configuration
    imap_host: Optional[str] = None
    imap_port: Optional[int] = 993
    imap_username: Optional[str] = None
    imap_password: Optional[str] = None  # Optional - don't update if not provided
    imap_use_ssl: Optional[bool] = True


class ProfileSettings(BaseModel):
    """Profile settings"""
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    company_name: Optional[str] = None
    phone: Optional[str] = None
    timezone: Optional[str] = "UTC"


class NotificationSettings(BaseModel):
    """Notification preferences"""
    email_notifications: bool = True
    lead_notifications: bool = True
    campaign_notifications: bool = True
    response_notifications: bool = True
    meeting_notifications: bool = True


class TestEmailRequest(BaseModel):
    """Test email request"""
    test_email: EmailStr
    smtp_config: SMTPConfig


# ============================================
# SMTP CONFIGURATION
# ============================================

@router.get("/settings/smtp")
async def get_smtp_config(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get user's SMTP configuration"""
    
    # Return stored config (passwords masked)
    return {
        "smtp_host": current_user.smtp_host or "",
        "smtp_port": current_user.smtp_port or 587,
        "smtp_username": current_user.smtp_username or "",
        "smtp_password": "********" if current_user.smtp_password else "",
        "smtp_use_tls": current_user.smtp_use_tls if current_user.smtp_use_tls is not None else True,
        "smtp_use_ssl": current_user.smtp_use_ssl if current_user.smtp_use_ssl is not None else False,
        "email_from_name": current_user.email_from_name or current_user.first_name or "",
        "email_from_address": current_user.email_from_address or current_user.email or "",
        "email_signature": current_user.email_signature or "",
        # IMAP Configuration
        "imap_host": current_user.imap_host or "",
        "imap_port": current_user.imap_port or 993,
        "imap_username": current_user.imap_username or "",
        "imap_password": "********" if current_user.imap_password else "",
        "imap_use_ssl": current_user.imap_use_ssl if current_user.imap_use_ssl is not None else True,
        "is_configured": bool(current_user.smtp_host and current_user.smtp_username),
        "imap_configured": bool(current_user.imap_host and current_user.imap_username and current_user.imap_password)
    }


@router.put("/settings/smtp")
async def update_smtp_config(
    config: SMTPConfig,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update SMTP configuration"""
    
    # Update user's SMTP settings
    current_user.smtp_host = config.smtp_host.strip() if config.smtp_host else None
    current_user.smtp_port = config.smtp_port
    current_user.smtp_username = config.smtp_username.strip() if config.smtp_username else None
    
    # Only update password if provided and not masked
    if config.smtp_password and config.smtp_password != "********":
        # Strip whitespace and encrypt before storing
        plain_password = config.smtp_password.strip()
        current_user.smtp_password = encrypt_password(plain_password)
    
    current_user.smtp_use_tls = config.smtp_use_tls
    current_user.smtp_use_ssl = config.smtp_use_ssl
    current_user.email_from_name = config.email_from_name.strip() if config.email_from_name else None
    current_user.email_from_address = config.email_from_address.strip() if config.email_from_address else None
    current_user.email_signature = config.email_signature
    
    # Update user's IMAP settings
    if config.imap_host:
        current_user.imap_host = config.imap_host.strip()
        current_user.imap_port = config.imap_port or 993
        current_user.imap_username = config.imap_username.strip() if config.imap_username else None
        
        # Only update IMAP password if provided and not masked
        if config.imap_password and config.imap_password != "********":
            current_user.imap_password = config.imap_password.strip()
        
        current_user.imap_use_ssl = config.imap_use_ssl if config.imap_use_ssl is not None else True
    
    db.commit()
    db.refresh(current_user)
    
    return {
        "success": True,
        "message": "SMTP and IMAP configuration updated successfully",
        "smtp_configured": bool(current_user.smtp_host and current_user.smtp_username and current_user.smtp_password),
        "imap_configured": bool(current_user.imap_host and current_user.imap_username and current_user.imap_password)
    }


@router.post("/settings/smtp/test")
async def test_smtp_connection(
    request: TestEmailRequest,
    background_tasks: BackgroundTasks
):
    """Test SMTP connection by sending a test email"""
    
    try:
        # Validate configuration
        if not request.smtp_config.smtp_host or not request.smtp_config.smtp_username or not request.smtp_config.smtp_password:
            raise HTTPException(
                status_code=400,
                detail="SMTP configuration incomplete. Please fill in all required fields."
            )
        
        # Strip whitespace from credentials
        smtp_host = request.smtp_config.smtp_host.strip()
        smtp_username = request.smtp_config.smtp_username.strip()
        smtp_password = request.smtp_config.smtp_password.strip()
        
        # Create test email
        msg = MIMEMultipart('alternative')
        msg['Subject'] = "Test Email from Oyi Lead Generator"
        msg['From'] = f"{request.smtp_config.email_from_name} <{request.smtp_config.email_from_address}>"
        msg['To'] = request.test_email
        
        # Email body
        html_body = f"""
        <html>
            <body style="font-family: Arial, sans-serif; padding: 20px;">
                <h2 style="color: #4F46E5;">✅ SMTP Configuration Test Successful!</h2>
                <p>Your email configuration is working correctly.</p>
                <p><strong>Configuration Details:</strong></p>
                <ul>
                    <li>SMTP Host: {smtp_host}</li>
                    <li>SMTP Port: {request.smtp_config.smtp_port}</li>
                    <li>Username: {smtp_username}</li>
                    <li>TLS: {'Enabled' if request.smtp_config.smtp_use_tls else 'Disabled'}</li>
                    <li>SSL: {'Enabled' if request.smtp_config.smtp_use_ssl else 'Disabled'}</li>
                </ul>
                <p>You can now use this configuration to send campaigns.</p>
                <hr style="margin: 20px 0; border: none; border-top: 1px solid #E5E7EB;">
                <p style="color: #6B7280; font-size: 12px;">
                    This is a test email from Oyi Lead Generator<br>
                    If you didn't request this test, please ignore this email.
                </p>
            </body>
        </html>
        """
        
        msg.attach(MIMEText(html_body, 'html'))
        
        # Connect and send
        if request.smtp_config.smtp_use_ssl:
            server = smtplib.SMTP_SSL(smtp_host, request.smtp_config.smtp_port, timeout=10)
        else:
            server = smtplib.SMTP(smtp_host, request.smtp_config.smtp_port, timeout=10)
            if request.smtp_config.smtp_use_tls:
                server.starttls()
        
        # Login with stripped credentials
        server.login(smtp_username, smtp_password)
        server.send_message(msg)
        server.quit()
        
        return {
            "success": True,
            "message": f"✅ Test email sent successfully to {request.test_email}! Check your inbox."
        }
        
    except smtplib.SMTPAuthenticationError as e:
        error_msg = str(e)
        raise HTTPException(
            status_code=400,
            detail=f"SMTP authentication failed. Please check your username and password. Error: {error_msg}"
        )
    except smtplib.SMTPConnectError as e:
        raise HTTPException(
            status_code=400,
            detail=f"Could not connect to SMTP server {request.smtp_config.smtp_host}:{request.smtp_config.smtp_port}. Error: {str(e)}"
        )
    except smtplib.SMTPException as e:
        raise HTTPException(
            status_code=400,
            detail=f"SMTP error: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"SMTP test failed: {str(e)}"
        )


# ============================================
# PROFILE SETTINGS
# ============================================

@router.get("/settings/profile")
async def get_profile_settings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get user profile settings"""
    
    return {
        "first_name": current_user.first_name or "",
        "last_name": current_user.last_name or "",
        "email": current_user.email,
        "company_name": current_user.company_name or "",
        "phone": current_user.phone or "",
        "timezone": current_user.timezone or "UTC",
        "role": current_user.role,
        "created_at": current_user.created_at.isoformat() if current_user.created_at else None
    }


@router.put("/settings/profile")
async def update_profile_settings(
    settings: ProfileSettings,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update user profile settings"""
    
    # Update fields
    if settings.first_name is not None:
        current_user.first_name = settings.first_name
    if settings.last_name is not None:
        current_user.last_name = settings.last_name
    if settings.company_name is not None:
        current_user.company_name = settings.company_name
    if settings.phone is not None:
        current_user.phone = settings.phone
    if settings.timezone is not None:
        current_user.timezone = settings.timezone
    
    db.commit()
    db.refresh(current_user)
    
    return {
        "success": True,
        "message": "Profile updated successfully",
        "profile": {
            "first_name": current_user.first_name,
            "last_name": current_user.last_name,
            "company_name": current_user.company_name,
            "phone": current_user.phone,
            "timezone": current_user.timezone
        }
    }


# ============================================
# NOTIFICATION SETTINGS
# ============================================

@router.get("/settings/notifications")
async def get_notification_settings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get notification preferences"""
    
    return {
        "email_notifications": current_user.email_notifications if hasattr(current_user, 'email_notifications') else True,
        "lead_notifications": current_user.lead_notifications if hasattr(current_user, 'lead_notifications') else True,
        "campaign_notifications": current_user.campaign_notifications if hasattr(current_user, 'campaign_notifications') else True,
        "response_notifications": current_user.response_notifications if hasattr(current_user, 'response_notifications') else True,
        "meeting_notifications": current_user.meeting_notifications if hasattr(current_user, 'meeting_notifications') else True
    }


@router.put("/settings/notifications")
async def update_notification_settings(
    settings: NotificationSettings,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update notification preferences"""
    
    # Update notification settings (if columns exist)
    if hasattr(current_user, 'email_notifications'):
        current_user.email_notifications = settings.email_notifications
    if hasattr(current_user, 'lead_notifications'):
        current_user.lead_notifications = settings.lead_notifications
    if hasattr(current_user, 'campaign_notifications'):
        current_user.campaign_notifications = settings.campaign_notifications
    if hasattr(current_user, 'response_notifications'):
        current_user.response_notifications = settings.response_notifications
    if hasattr(current_user, 'meeting_notifications'):
        current_user.meeting_notifications = settings.meeting_notifications
    
    db.commit()
    
    return {
        "success": True,
        "message": "Notification settings updated successfully"
    }


# ============================================
# ACCOUNT SETTINGS
# ============================================

@router.get("/settings/account")
async def get_account_info(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get account information and quotas"""
    
    # Get organization from user_organizations relationship
    organization = None
    package_name = "No Package"
    
    if current_user.user_organizations and len(current_user.user_organizations) > 0:
        # Get the first organization the user belongs to
        user_org = current_user.user_organizations[0]
        organization = user_org.organization
        
        # Get package info
        if organization and organization.package:
            package_name = organization.package.display_name
        else:
            package_name = "Free Trial"
    
    # Calculate usage from actual data
    lead_generation_used = 0
    email_sending_used = 0
    
    if organization:
        # Count leads created this month
        from datetime import datetime, timedelta
        from app.models.lead import Lead
        from app.models.campaign import Campaign
        
        month_start = datetime.utcnow().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        
        lead_generation_used = db.query(Lead).filter(
            Lead.organization_id == organization.id,
            Lead.created_at >= month_start
        ).count()
        
        # Count emails sent this month from campaigns
        email_sending_used = db.query(Campaign).filter(
            Campaign.organization_id == organization.id,
            Campaign.created_at >= month_start
        ).with_entities(func.sum(Campaign.emails_sent)).scalar() or 0
    
    return {
        "user_id": current_user.id,
        "email": current_user.email,
        "role": current_user.role.value if hasattr(current_user.role, 'value') else str(current_user.role),
        "is_verified": current_user.is_email_verified,
        "organization": {
            "id": organization.id if organization else None,
            "name": organization.name if organization else "No Organization",
            "package_name": package_name
        },
        "quotas": {
            "lead_generation_limit": organization.lead_generation_limit if organization else 100,
            "lead_generation_used": lead_generation_used,
            "email_sending_limit": organization.email_sending_limit if organization else 1000,
            "email_sending_used": email_sending_used
        },
        "created_at": current_user.created_at.isoformat() if current_user.created_at else None
    }

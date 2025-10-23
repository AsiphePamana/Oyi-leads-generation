from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User, UserRole
from app.services.email_service import EmailService
from app.services.rate_limit_service import rate_limit_service
from app.workers.email_tasks import test_email_configuration

router = APIRouter()


@router.post("/test-config")
async def test_email_configuration_endpoint(
    current_user: User = Depends(get_current_user)
):
    """Test email configuration and connectivity"""
    
    # Only admins and super admins can test email configuration
    if current_user.role not in [UserRole.ADMIN, UserRole.SUPER_ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions to test email configuration"
        )
    
    # Create EmailService with current user's SMTP settings
    try:
        email_service = EmailService(user=current_user)
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )
    
    # Test email configuration
    result = email_service.test_email_connection()
    
    if not result["success"]:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Email configuration test failed: {result['error']}"
        )
    
    return {
        "status": "success",
        "message": "Email configuration is working correctly",
        "smtp_host": email_service.smtp_host,
        "smtp_port": email_service.smtp_port,
        "from_address": email_service.from_address
    }


@router.post("/send-test-email")
async def send_test_email(
    recipient_email: str,
    current_user: User = Depends(get_current_user)
):
    """Send a test email to verify email sending functionality"""
    
    # Only admins and super admins can send test emails
    if current_user.role not in [UserRole.ADMIN, UserRole.SUPER_ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions to send test emails"
        )
    
    # Validate email configuration first
    if not email_service.validate_email_config():
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Email configuration is incomplete"
        )
    
    # Send test email
    subject = "Test Email from Oyi Lead Generator"
    html_content = f"""
    <html>
    <body>
        <h2>Email Configuration Test</h2>
        <p>This is a test email from the Oyi Lead Generator system.</p>
        <p><strong>Sent by:</strong> {current_user.email}</p>
        <p><strong>Timestamp:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}</p>
        <p>If you received this email, the email configuration is working correctly!</p>
    </body>
    </html>
    """
    
    text_content = f"""
    Email Configuration Test
    
    This is a test email from the Oyi Lead Generator system.
    
    Sent by: {current_user.email}
    Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}
    
    If you received this email, the email configuration is working correctly!
    """
    
    result = email_service.send_email_sync(
        to_email=recipient_email,
        to_name="Test Recipient",
        subject=subject,
        html_content=html_content,
        text_content=text_content
    )
    
    if not result["success"]:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to send test email: {result['error']}"
        )
    
    return {
        "status": "success",
        "message": f"Test email sent successfully to {recipient_email}",
        "message_id": result.get("message_id")
    }


@router.get("/rate-limits/organization/{organization_id}")
async def get_organization_rate_limits(
    organization_id: int,
    current_user: User = Depends(get_current_user)
):
    """Get current rate limit usage for an organization"""
    
    # TODO: Add organization membership check
    
    usage_stats = rate_limit_service.get_organization_usage(organization_id)
    
    return usage_stats


@router.get("/rate-limits/user/{user_id}")
async def get_user_rate_limits(
    user_id: int,
    current_user: User = Depends(get_current_user)
):
    """Get current rate limit usage for a user"""
    
    # Users can only check their own rate limits unless they're admin
    if current_user.id != user_id and current_user.role not in [UserRole.ADMIN, UserRole.SUPER_ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions to view rate limits"
        )
    
    usage_stats = rate_limit_service.get_user_usage(user_id)
    
    return usage_stats


@router.post("/rate-limits/reset")
async def reset_rate_limits(
    identifier: str,
    window: str = None,
    current_user: User = Depends(get_current_user)
):
    """Reset rate limits for a specific identifier (admin only)"""
    
    # Only super admins can reset rate limits
    if current_user.role != UserRole.SUPER_ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only super admins can reset rate limits"
        )
    
    result = rate_limit_service.reset_usage(identifier, window)
    
    if not result["success"]:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to reset rate limits: {result.get('error')}"
        )
    
    return result


@router.get("/config/status")
async def get_email_config_status(
    current_user: User = Depends(get_current_user)
):
    """Get email configuration status"""
    
    # Only admins and super admins can view configuration status
    if current_user.role not in [UserRole.ADMIN, UserRole.SUPER_ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions to view email configuration"
        )
    
    config_valid = email_service.validate_email_config()
    
    return {
        "configuration_valid": config_valid,
        "smtp_host": email_service.smtp_host if config_valid else "Not configured",
        "smtp_port": email_service.smtp_port if config_valid else None,
        "from_address": email_service.from_address if config_valid else "Not configured",
        "tracking_enabled": email_service.tracking_enabled,
        "tracking_domain": email_service.tracking_domain
    }

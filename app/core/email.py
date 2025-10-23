"""
Email utilities for sending verification emails, invitations, etc.
For now, this is a mock implementation. In production, you would integrate
with services like SendGrid, AWS SES, or SMTP.
"""
import logging
from typing import Optional
from app.core.config import settings

logger = logging.getLogger(__name__)

class EmailService:
    """Mock email service for development"""
    
    @staticmethod
    def send_verification_email(email: str, token: str, user_name: Optional[str] = None) -> bool:
        """Send email verification email"""
        verification_url = f"http://localhost:3000/verify-email?token={token}"
        
        # Mock email sending - in production, use real email service
        logger.info(f"📧 MOCK EMAIL - Email Verification")
        logger.info(f"   To: {email}")
        logger.info(f"   Subject: Verify your email address")
        logger.info(f"   Verification URL: {verification_url}")
        
        # In production, implement actual email sending here
        # Example with SendGrid, AWS SES, or SMTP
        
        return True
    
    @staticmethod
    def send_password_reset_email(email: str, token: str, user_name: Optional[str] = None) -> bool:
        """Send password reset email"""
        reset_url = f"http://localhost:3000/reset-password?token={token}"
        
        # Mock email sending
        logger.info(f"📧 MOCK EMAIL - Password Reset")
        logger.info(f"   To: {email}")
        logger.info(f"   Subject: Reset your password")
        logger.info(f"   Reset URL: {reset_url}")
        
        return True
    
    @staticmethod
    def send_organization_invitation(
        email: str, 
        token: str, 
        organization_name: str,
        invited_by_name: str,
        role: str,
        message: Optional[str] = None
    ) -> bool:
        """Send organization invitation email"""
        invitation_url = f"http://localhost:3000/accept-invitation?token={token}"
        
        # Mock email sending
        logger.info(f"📧 MOCK EMAIL - Organization Invitation")
        logger.info(f"   To: {email}")
        logger.info(f"   Subject: Invitation to join {organization_name}")
        logger.info(f"   Invited by: {invited_by_name}")
        logger.info(f"   Role: {role}")
        logger.info(f"   Invitation URL: {invitation_url}")
        if message:
            logger.info(f"   Message: {message}")
        
        return True
    
    @staticmethod
    def send_team_invitation(
        to_email: str,
        first_name: str,
        invited_by_name: str,
        organization_name: str,
        invitation_link: str,
        message: Optional[str] = None
    ) -> bool:
        """Send team invitation email"""
        
        # Mock email sending (in production, use real email service)
        logger.info(f"📧 MOCK EMAIL - Team Invitation")
        logger.info(f"   To: {to_email}")
        logger.info(f"   Subject: You've been invited to join {organization_name}")
        logger.info(f"   Recipient: {first_name}")
        logger.info(f"   Invited by: {invited_by_name}")
        logger.info(f"   Organization: {organization_name}")
        logger.info(f"   Invitation URL: {invitation_link}")
        if message:
            logger.info(f"   Personal Message: {message}")
        logger.info(f"   ✅ Email logged (mock mode)")
        
        return True

    @staticmethod
    def send_email(
        to_email: str,
        subject: str,
        body: str,
        from_email: Optional[str] = None
    ) -> bool:
        """Send a generic email"""
        # Mock email sending
        logger.info(f"📧 MOCK EMAIL - Generic Email")
        logger.info(f"   To: {to_email}")
        logger.info(f"   From: {from_email or 'noreply@oyileads.com'}")
        logger.info(f"   Subject: {subject}")
        logger.info(f"   Body: {body[:100]}...")
        
        return True

    @staticmethod
    def send_enterprise_inquiry(
        to_emails: list,
        cc_emails: list,
        package_name: str,
        company_name: str,
        industry: str,
        company_size: str,
        team_members: str,
        lead_volume: str,
        email_volume: str,
        contact_name: str,
        contact_email: str,
        phone: Optional[str],
        additional_requirements: Optional[str],
        submitted_by_user_id: int,
        submitted_by_email: str
    ) -> bool:
        """Send enterprise inquiry email to sales team"""
        
        logger.info(f"📧 MOCK EMAIL - Enterprise Inquiry")
        logger.info(f"   To: {', '.join(to_emails)}")
        logger.info(f"   CC: {', '.join(cc_emails)}")
        logger.info(f"   Subject: Enterprise Package Inquiry - {company_name}")
        logger.info(f"")
        logger.info(f"   COMPANY INFORMATION:")
        logger.info(f"   ━━━━━━━━━━━━━━━━━━━━━")
        logger.info(f"   Company Name: {company_name}")
        logger.info(f"   Industry: {industry}")
        logger.info(f"   Company Size: {company_size}")
        logger.info(f"")
        logger.info(f"   USAGE REQUIREMENTS:")
        logger.info(f"   ━━━━━━━━━━━━━━━━━━━━━")
        logger.info(f"   Sales/Marketing Team Members: {team_members}")
        logger.info(f"   Current Lead Volume: {lead_volume} per month")
        logger.info(f"   Expected Email Volume: {email_volume} per month")
        logger.info(f"")
        logger.info(f"   CONTACT DETAILS:")
        logger.info(f"   ━━━━━━━━━━━━━━━━━━━━━")
        logger.info(f"   Name: {contact_name}")
        logger.info(f"   Email: {contact_email}")
        logger.info(f"   Phone: {phone or 'Not provided'}")
        logger.info(f"")
        if additional_requirements:
            logger.info(f"   Additional Requirements:")
            logger.info(f"   {additional_requirements}")
            logger.info(f"")
        logger.info(f"   Submitted by User ID: {submitted_by_user_id}")
        logger.info(f"   Submitted by Email: {submitted_by_email}")
        logger.info(f"   ✅ Email logged (mock mode)")
        
        return True

    @staticmethod
    def send_enterprise_inquiry_confirmation(
        to_email: str,
        contact_name: str,
        company_name: str
    ) -> bool:
        """Send confirmation email to user who submitted inquiry"""
        
        logger.info(f"📧 MOCK EMAIL - Enterprise Inquiry Confirmation")
        logger.info(f"   To: {to_email}")
        logger.info(f"   Subject: Thank You for Your Interest in OYI Drive Enterprise")
        logger.info(f"   ")
        logger.info(f"   Dear {contact_name},")
        logger.info(f"   ")
        logger.info(f"   Thank you for your interest in OYI Drive Enterprise package for {company_name}.")
        logger.info(f"   ")
        logger.info(f"   Our sales team has received your inquiry and will review your requirements.")
        logger.info(f"   We'll get back to you within 24 hours at {to_email}.")
        logger.info(f"   ")
        logger.info(f"   For urgent inquiries, you can reach us at:")
        logger.info(f"   Email: sales@sics.co.za")
        logger.info(f"   ")
        logger.info(f"   Best regards,")
        logger.info(f"   OYI Drive Sales Team")
        logger.info(f"   ✅ Confirmation email logged (mock mode)")
        
        return True

# Create a global instance of MockEmailService for system emails
# (verification, password reset, invitations)
email_service = EmailService()

# Convenience function for backward compatibility (DEPRECATED - requires user)
def send_email(to_email: str, subject: str, body: str, from_email: Optional[str] = None, user=None) -> bool:
    """
    Send email using the email service (DEPRECATED)
    
    NOTE: This function is deprecated. Use EmailService(user=user).send_email_sync() instead.
    Each user must have their own SMTP settings configured.
    """
    if not user:
        raise ValueError("User with SMTP settings is required to send emails")
    
    email_service = EmailService(user=user)
    return email_service.send_email_sync(
        to_email=to_email,
        to_name="",
        subject=subject,
        text_content=body
    )["success"]

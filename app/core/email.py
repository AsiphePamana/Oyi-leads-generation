"""
Email utilities for sending verification emails, invitations, etc.
For now, this is a mock implementation. In production, you would integrate
with services like SendGrid, AWS SES, or SMTP.
"""
import logging
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional, List
from app.core.config import settings

logger = logging.getLogger(__name__)

class EmailService:
    """Email service for system emails (verification, invitations, contact forms)"""
    
    @staticmethod
    def _send_smtp_email(
        to_emails: List[str],
        subject: str,
        body: str,
        cc_emails: Optional[List[str]] = None,
        is_html: bool = False
    ) -> bool:
        """Send email via SMTP if configured, otherwise log to console"""
        
        # Check if SMTP is configured
        if not settings.SMTP_HOST or not settings.SMTP_USERNAME or not settings.SMTP_PASSWORD:
            logger.warning("SMTP not configured. Email will only be logged to console.")
            logger.info(f"📧 MOCK EMAIL (SMTP not configured)")
            logger.info(f"   To: {', '.join(to_emails)}")
            if cc_emails:
                logger.info(f"   CC: {', '.join(cc_emails)}")
            logger.info(f"   Subject: {subject}")
            logger.info(f"   Body preview: {body[:200]}...")
            return False
        
        try:
            # Create email message
            msg = MIMEMultipart()
            msg['From'] = f"{settings.EMAIL_FROM_NAME} <{settings.EMAIL_FROM_ADDRESS or settings.SMTP_USERNAME}>"
            msg['To'] = ', '.join(to_emails)
            if cc_emails:
                msg['CC'] = ', '.join(cc_emails)
            msg['Subject'] = subject
            
            # Attach body
            mime_type = 'html' if is_html else 'plain'
            msg.attach(MIMEText(body, mime_type))
            
            # Connect to SMTP server and send
            all_recipients = to_emails + (cc_emails or [])
            
            if settings.SMTP_USE_SSL:
                with smtplib.SMTP_SSL(settings.SMTP_HOST, settings.SMTP_PORT) as server:
                    server.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
                    server.sendmail(settings.SMTP_USERNAME, all_recipients, msg.as_string())
            else:
                with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
                    if settings.SMTP_USE_TLS:
                        server.starttls()
                    server.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
                    server.sendmail(settings.SMTP_USERNAME, all_recipients, msg.as_string())
            
            logger.info(f"✅ Email sent successfully to {', '.join(to_emails)}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to send email: {str(e)}")
            logger.error(f"   To: {', '.join(to_emails)}")
            logger.error(f"   Subject: {subject}")
            return False
    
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
    def send_super_admin_invitation(
        to_email: str,
        invitation_link: str,
        invited_by_name: str,
        first_name: Optional[str] = None,
        last_name: Optional[str] = None
    ) -> bool:
        """Send Super Admin invitation email via SMTP"""
        
        recipient_name = first_name or to_email.split('@')[0]
        
        subject = "Invitation to Become a Super Admin - OYI Drive"
        
        body = f"""Dear {recipient_name},

You have been invited to become a Super Admin for OYI Drive Lead Generation Platform.

═══════════════════════════════════════════════

INVITATION DETAILS:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Invited by: {invited_by_name}
Role: Super Administrator
Access Level: Full System Access

WHAT IS A SUPER ADMIN?
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
As a Super Admin, you will have:
✓ Full access to the platform
✓ Ability to manage all organizations
✓ Control over system settings
✓ User management capabilities
✓ Access to analytics and reports

ACCEPT YOUR INVITATION:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Click the link below to accept this invitation and set your password:

{invitation_link}

⏰ This invitation will expire in 7 days.

═══════════════════════════════════════════════

If you did not expect this invitation or have any questions, 
please contact {invited_by_name}.

Best regards,
OYI Drive Team

═══════════════════════════════════════════════
This is an automated message. Please do not reply to this email.
"""
        
        return EmailService._send_smtp_email(
            to_emails=[to_email],
            subject=subject,
            body=body,
            is_html=False
        )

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
        
        subject = f"Enterprise Package Inquiry - {company_name}"
        
        # Create email body
        body = f"""New Enterprise Package Inquiry

COMPANY INFORMATION:
━━━━━━━━━━━━━━━━━━━━━
Company Name: {company_name}
Industry: {industry}
Company Size: {company_size}

USAGE REQUIREMENTS:
━━━━━━━━━━━━━━━━━━━━━
Sales/Marketing Team Members: {team_members}
Current Lead Volume: {lead_volume} per month
Expected Email Volume: {email_volume} per month

CONTACT DETAILS:
━━━━━━━━━━━━━━━━━━━━━
Name: {contact_name}
Email: {contact_email}
Phone: {phone or 'Not provided'}

"""
        
        if additional_requirements:
            body += f"""Additional Requirements:
{additional_requirements}

"""
        
        body += f"""━━━━━━━━━━━━━━━━━━━━━
Submitted by User ID: {submitted_by_user_id}
Submitted by: {submitted_by_email}
Package: {package_name}
"""
        
        # Send via SMTP
        return EmailService._send_smtp_email(
            to_emails=to_emails,
            subject=subject,
            body=body,
            cc_emails=cc_emails,
            is_html=False
        )

    @staticmethod
    def send_enterprise_inquiry_confirmation(
        to_email: str,
        contact_name: str,
        company_name: str
    ) -> bool:
        """Send confirmation email to user who submitted inquiry"""
        
        subject = "Thank You for Your Interest in OYI Drive Enterprise"
        
        body = f"""Dear {contact_name},

Thank you for your interest in OYI Drive Enterprise package for {company_name}.

Our sales team has received your inquiry and will review your requirements.
We'll get back to you within 24 hours at {to_email}.

For urgent inquiries, you can reach us at:
Email: sales@sics.co.za

Best regards,
OYI Drive Sales Team
"""
        
        # Send via SMTP
        return EmailService._send_smtp_email(
            to_emails=[to_email],
            subject=subject,
            body=body,
            is_html=False
        )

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

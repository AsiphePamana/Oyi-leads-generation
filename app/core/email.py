"""
Email utilities for sending verification emails, invitations, etc.
For now, this is a mock implementation. In production, you would integrate
with services like SendGrid, AWS SES, or SMTP.
"""
import logging
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional, List, TYPE_CHECKING
from app.core.config import settings

if TYPE_CHECKING:
    from app.models.user import User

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
            logger.info(f" MOCK EMAIL (SMTP not configured)")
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
            
            logger.info(f" Email sent successfully to {', '.join(to_emails)}")
            return True
            
        except Exception as e:
            logger.error(f" Failed to send email: {str(e)}")
            logger.error(f"   To: {', '.join(to_emails)}")
            logger.error(f"   Subject: {subject}")
            return False
    
    @staticmethod
    def send_verification_email(email: str, token: str, user_name: Optional[str] = None) -> bool:
        """Send email verification email using dedicated verification SMTP"""
        verification_url = f"{settings.FRONTEND_URL}/verify-email?token={token}"
        
        recipient_name = user_name or email.split('@')[0]
        subject = "Verify Your Email Address - OYI Drive"
        
        body = f"""Hello {recipient_name},

Welcome to OYI Drive Lead Generation Platform!

Please verify your email address by clicking the link below:

{verification_url}

This link will expire in 24 hours.

If you did not create an account, please ignore this email.

Best regards,
OYI Drive Team


This is an automated message. Please do not reply to this email.
"""
        
        # Use system SMTP credentials from config
        VERIFICATION_SMTP_HOST = settings.SYSTEM_SMTP_HOST
        VERIFICATION_SMTP_PORT = settings.SYSTEM_SMTP_PORT
        VERIFICATION_SMTP_USERNAME = settings.SYSTEM_SMTP_USERNAME
        VERIFICATION_SMTP_PASSWORD = settings.SYSTEM_SMTP_PASSWORD
        VERIFICATION_USE_TLS = settings.SYSTEM_SMTP_USE_TLS
        
        try:
            # Create email message
            msg = MIMEMultipart()
            msg['From'] = f"OYI Drive <{VERIFICATION_SMTP_USERNAME}>"
            msg['To'] = email
            msg['Subject'] = subject
            
            # Attach body
            msg.attach(MIMEText(body, 'plain'))
            
            # Send via dedicated verification SMTP
            with smtplib.SMTP(VERIFICATION_SMTP_HOST, VERIFICATION_SMTP_PORT, timeout=30) as server:
                if VERIFICATION_USE_TLS:
                    server.starttls()
                server.login(VERIFICATION_SMTP_USERNAME, VERIFICATION_SMTP_PASSWORD)
                server.sendmail(VERIFICATION_SMTP_USERNAME, [email], msg.as_string())
            
            logger.info(f" Verification email sent successfully to {email}")
            return True
            
        except smtplib.SMTPAuthenticationError as e:
            logger.error(f" Verification email authentication failed: {e}")
            return False
        except Exception as e:
            logger.error(f" Failed to send verification email to {email}: {e}")
            return False
    
    @staticmethod
    def send_password_reset_email(email: str, token: str, user_name: Optional[str] = None) -> bool:
        """Send password reset email using dedicated system SMTP"""
        reset_url = f"{settings.FRONTEND_URL}/reset-password?token={token}"
        
        recipient_name = user_name or email.split('@')[0]
        subject = "Reset Your Password - OYI Drive"
        
        body = f"""Hello {recipient_name},

We received a request to reset your password for your OYI Drive account.

Click the link below to reset your password:

{reset_url}

This link will expire in 24 hours.

If you did not request a password reset, please ignore this email and your password will remain unchanged.

Best regards,
OYI Drive Team


This is an automated message. Please do not reply to this email.
"""
        
        # Use system SMTP credentials from config
        SYSTEM_SMTP_HOST = settings.SYSTEM_SMTP_HOST
        SYSTEM_SMTP_PORT = settings.SYSTEM_SMTP_PORT
        SYSTEM_SMTP_USERNAME = settings.SYSTEM_SMTP_USERNAME
        SYSTEM_SMTP_PASSWORD = settings.SYSTEM_SMTP_PASSWORD
        SYSTEM_USE_TLS = settings.SYSTEM_SMTP_USE_TLS
        
        try:
            # Create email message
            msg = MIMEMultipart()
            msg['From'] = f"OYI Drive <{SYSTEM_SMTP_USERNAME}>"
            msg['To'] = email
            msg['Subject'] = subject
            
            # Attach body
            msg.attach(MIMEText(body, 'plain'))
            
            # Send via system SMTP
            with smtplib.SMTP(SYSTEM_SMTP_HOST, SYSTEM_SMTP_PORT, timeout=30) as server:
                if SYSTEM_USE_TLS:
                    server.starttls()
                server.login(SYSTEM_SMTP_USERNAME, SYSTEM_SMTP_PASSWORD)
                server.sendmail(SYSTEM_SMTP_USERNAME, [email], msg.as_string())
            
            logger.info(f" Password reset email sent successfully to {email}")
            return True
            
        except smtplib.SMTPAuthenticationError as e:
            logger.error(f" Password reset email authentication failed: {e}")
            return False
        except Exception as e:
            logger.error(f" Failed to send password reset email to {email}: {e}")
            return False
    
    @staticmethod
    def send_organization_invitation(
        email: str, 
        token: str, 
        organization_name: str,
        invited_by_name: str,
        role: str,
        message: Optional[str] = None,
        sender_user: Optional["User"] = None
    ) -> bool:
        """Send organization invitation email using sender's SMTP"""
        from app.services.enhanced_email_service import EnhancedEmailService
        
        invitation_url = f"{settings.FRONTEND_URL}/accept-invitation?token={token}"
        
        subject = f"Invitation to join {organization_name}"
        
        # Prepare optional message section (avoid backslash in f-string)
        message_section = f"Personal Message:\n{message}\n\n" if message else ""
        
        body = f"""Hello,

{invited_by_name} has invited you to join {organization_name} on OYI Drive.

Your Role: {role}

{message_section}To accept this invitation, click the link below:

{invitation_url}

This invitation will expire in 7 days.

Best regards,
OYI Drive Team
"""
        
        # If sender_user provided, use their SMTP; otherwise use system SMTP
        if sender_user and sender_user.smtp_host:
            # Use sender's personal SMTP
            success = EnhancedEmailService.send_with_user_smtp(
                user=sender_user,
                to_email=email,
                subject=subject,
                body=body
            )
            if success:
                logger.info(f" Invitation sent to {email} from {sender_user.email}'s SMTP")
            return success
        else:
            # Fallback to system SMTP
            return EnhancedEmailService.send_with_system_smtp(
                to_email=email,
                subject=subject,
                body=body
            )
    
    @staticmethod
    def send_team_invitation(
        to_email: str,
        first_name: str,
        invited_by_name: str,
        organization_name: str,
        invitation_link: str,
        message: Optional[str] = None
    ) -> bool:
        """Send team invitation email via SMTP"""
        
        recipient_name = first_name or to_email.split('@')[0]
        
        subject = f"You've been invited to join {organization_name} - OYI Drive"
        
        # Build message section if provided
        message_section = ""
        if message:
            message_section = f"\n\nPERSONAL MESSAGE FROM {invited_by_name.upper()}:\n\n{message}\n\n"
        
        body = f"""Dear {recipient_name},

You have been invited to join {organization_name} on OYI Drive Lead Generation Platform.


INVITATION DETAILS:

Organization: {organization_name}
Invited by: {invited_by_name}
Role: Team Member{message_section}

ACCEPT YOUR INVITATION:

Click the link below to accept this invitation and create your account:

{invitation_link}

⏰ This invitation will expire in 7 days.



If you did not expect this invitation or have any questions, 
please contact {invited_by_name}.

Best regards,
OYI Drive Team


This is an automated message. Please do not reply to this email.
"""
        
        # Use system SMTP credentials from config
        SYSTEM_SMTP_HOST = settings.SYSTEM_SMTP_HOST
        SYSTEM_SMTP_PORT = settings.SYSTEM_SMTP_PORT
        SYSTEM_SMTP_USERNAME = settings.SYSTEM_SMTP_USERNAME
        SYSTEM_SMTP_PASSWORD = settings.SYSTEM_SMTP_PASSWORD
        SYSTEM_USE_TLS = settings.SYSTEM_SMTP_USE_TLS
        
        try:
            # Create email message
            msg = MIMEMultipart()
            msg['From'] = f"OYI Drive <{SYSTEM_SMTP_USERNAME}>"
            msg['To'] = to_email
            msg['Subject'] = subject
            
            # Attach body
            msg.attach(MIMEText(body, 'plain'))
            
            # Send via system SMTP
            with smtplib.SMTP(SYSTEM_SMTP_HOST, SYSTEM_SMTP_PORT, timeout=30) as server:
                if SYSTEM_USE_TLS:
                    server.starttls()
                server.login(SYSTEM_SMTP_USERNAME, SYSTEM_SMTP_PASSWORD)
                server.sendmail(SYSTEM_SMTP_USERNAME, [to_email], msg.as_string())
            
            logger.info(f" Team invitation email sent successfully to {to_email}")
            return True
            
        except smtplib.SMTPAuthenticationError as e:
            logger.error(f" Team invitation email authentication failed: {e}")
            return False
        except Exception as e:
            logger.error(f" Failed to send team invitation email to {to_email}: {e}")
            return False

    @staticmethod
    def send_email(
        to_email: str,
        subject: str,
        body: str,
        from_email: Optional[str] = None
    ) -> bool:
        """Send a generic email"""
        # Mock email sending
        logger.info(f" MOCK EMAIL - Generic Email")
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



INVITATION DETAILS:

Invited by: {invited_by_name}
Role: Super Administrator
Access Level: Full System Access

WHAT IS A SUPER ADMIN?

As a Super Admin, you will have:
✓ Full access to the platform
✓ Ability to manage all organizations
✓ Control over system settings
✓ User management capabilities
✓ Access to analytics and reports

ACCEPT YOUR INVITATION:

Click the link below to accept this invitation and set your password:

{invitation_link}

⏰ This invitation will expire in 7 days.



If you did not expect this invitation or have any questions, 
please contact {invited_by_name}.

Best regards,
OYI Drive Team


This is an automated message. Please do not reply to this email.
"""
        
        # Use system SMTP credentials from config
        SYSTEM_SMTP_HOST = settings.SYSTEM_SMTP_HOST
        SYSTEM_SMTP_PORT = settings.SYSTEM_SMTP_PORT
        SYSTEM_SMTP_USERNAME = settings.SYSTEM_SMTP_USERNAME
        SYSTEM_SMTP_PASSWORD = settings.SYSTEM_SMTP_PASSWORD
        SYSTEM_USE_TLS = settings.SYSTEM_SMTP_USE_TLS
        
        try:
            # Create email message
            msg = MIMEMultipart()
            msg['From'] = f"OYI Drive <{SYSTEM_SMTP_USERNAME}>"
            msg['To'] = to_email
            msg['Subject'] = subject
            
            # Attach body
            msg.attach(MIMEText(body, 'plain'))
            
            # Send via system SMTP
            with smtplib.SMTP(SYSTEM_SMTP_HOST, SYSTEM_SMTP_PORT, timeout=30) as server:
                if SYSTEM_USE_TLS:
                    server.starttls()
                server.login(SYSTEM_SMTP_USERNAME, SYSTEM_SMTP_PASSWORD)
                server.sendmail(SYSTEM_SMTP_USERNAME, [to_email], msg.as_string())
            
            logger.info(f"✅ Super Admin invitation email sent successfully to {to_email}")
            return True
            
        except smtplib.SMTPAuthenticationError as e:
            logger.error(f"❌ Super Admin invitation email authentication failed: {e}")
            return False
        except Exception as e:
            logger.error(f"❌ Failed to send Super Admin invitation email to {to_email}: {e}")
            return False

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

Company Name: {company_name}
Industry: {industry}
Company Size: {company_size}

USAGE REQUIREMENTS:

Sales/Marketing Team Members: {team_members}
Current Lead Volume: {lead_volume} per month
Expected Email Volume: {email_volume} per month

CONTACT DETAILS:

Name: {contact_name}
Email: {contact_email}
Phone: {phone or 'Not provided'}

"""
        
        if additional_requirements:
            body += f"""Additional Requirements:
{additional_requirements}

"""
        
        body += f"""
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
Email: {settings.SALES_CONTACT_EMAIL}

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

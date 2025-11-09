import asyncio
import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from typing import List, Optional, Dict, Any
from datetime import datetime, timezone
import uuid
import re
from jinja2 import Template
import aiosmtplib

from app.core.config import settings
from app.core.database import get_db
from app.core.encryption import decrypt_password
from app.models.email_send import EmailSend, EmailStatus
from app.models.email_event import EmailEvent, EventType
from app.models.email_template import EmailTemplate
from app.models.lead import Lead
from app.models.user import User
from app.models.organization import Organization


class EmailService:
    """Service for sending and tracking emails"""
    
    def __init__(self, user: Optional[User] = None):
        """Initialize EmailService with user-specific SMTP settings (REQUIRED)
        
        Args:
            user: User object with SMTP settings. MUST have SMTP configured.
        
        Raises:
            ValueError: If user is None or doesn't have SMTP settings configured
        """
        # REQUIRE user-specific SMTP settings - NO GLOBAL FALLBACK
        if not user:
            raise ValueError("User is required for sending emails. Each user must configure their own SMTP settings.")
        
        if not (user.smtp_host and user.smtp_username and user.smtp_password):
            raise ValueError(
                f"User {user.email} must configure SMTP settings before sending emails. "
                "Please go to Profile Settings > Email Configuration to set up your SMTP server."
            )
        
        # Use ONLY user's SMTP settings
        self.smtp_host = user.smtp_host
        self.smtp_port = user.smtp_port or 587
        self.smtp_username = user.smtp_username
        # Decrypt password from database before using
        self.smtp_password = decrypt_password(user.smtp_password)
        self.smtp_use_tls = user.smtp_use_tls if user.smtp_use_tls is not None else True
        self.smtp_use_ssl = user.smtp_use_ssl if user.smtp_use_ssl is not None else False
        self.from_name = user.first_name or user.email
        self.from_address = user.email
        self.reply_to = user.email
        self.is_user_smtp = True
        
        self.tracking_domain = settings.EMAIL_TRACKING_DOMAIN
        self.tracking_enabled = settings.EMAIL_TRACKING_ENABLED
    
    def validate_email_config(self) -> bool:
        """Validate email configuration"""
        required_fields = [
            self.smtp_host,
            self.smtp_username,
            self.smtp_password,
            self.from_address
        ]
        return all(field for field in required_fields)
    
    def test_connection(self) -> Dict[str, Any]:
        """Test SMTP connection before sending campaign
        
        Returns:
            Dict with success status and error message if failed
        """
        import smtplib
        import ssl
        
        try:
            # Create SMTP connection
            if self.smtp_use_ssl:
                context = ssl.create_default_context()
                server = smtplib.SMTP_SSL(self.smtp_host, self.smtp_port, context=context, timeout=10)
            else:
                server = smtplib.SMTP(self.smtp_host, self.smtp_port, timeout=10)
                if self.smtp_use_tls:
                    server.starttls()
            
            # Login test
            server.login(self.smtp_username, self.smtp_password)
            server.quit()
            
            return {"success": True, "message": "SMTP connection successful"}
            
        except smtplib.SMTPAuthenticationError as e:
            return {"success": False, "error": f"SMTP authentication failed: {str(e)}"}
        except smtplib.SMTPException as e:
            return {"success": False, "error": f"SMTP error: {str(e)}"}
        except Exception as e:
            return {"success": False, "error": f"Connection failed: {str(e)}"}
    
    def render_template_content(
        self, 
        template_content: str, 
        variables: Dict[str, Any]
    ) -> str:
        """Render template content with variables using Jinja2"""
        try:
            template = Template(template_content)
            return template.render(**variables)
        except Exception as e:
            # If template rendering fails, return original content
            return template_content
    
    def prepare_email_variables(
        self, 
        lead: Lead, 
        user: User, 
        organization: Organization,
        email_send: EmailSend
    ) -> Dict[str, Any]:
        """Prepare variables for email template rendering"""
        variables = {
            # Lead variables
            "first_name": lead.first_name,
            "last_name": lead.last_name,
            "full_name": lead.full_name,
            "email": lead.email,
            "phone": lead.phone or "",
            "company": lead.company or "",
            "job_title": lead.job_title or "",
            "estimated_value": str(lead.estimated_value) if lead.estimated_value else "",
            
            # Organization variables
            "organization_name": organization.name,
            "organization_website": organization.website or "",
            
            # Sender variables
            "sender_first_name": user.first_name or "",
            "sender_last_name": user.last_name or "",
            "sender_full_name": f"{user.first_name or ''} {user.last_name or ''}".strip(),
            "sender_email": user.email,
            
            # System variables
            "current_date": datetime.now().strftime("%B %d, %Y"),
            "current_time": datetime.now().strftime("%I:%M %p"),
            "tracking_pixel": self.get_tracking_pixel_url(email_send.tracking_id) if self.tracking_enabled else "",
            "unsubscribe_link": self.get_unsubscribe_url(email_send.tracking_id),
        }
        
        return variables
    
    def get_tracking_pixel_url(self, tracking_id: str) -> str:
        """Generate tracking pixel URL for email opens"""
        return f"http://{self.tracking_domain}/api/v1/email/track/open/{tracking_id}"
    
    def get_unsubscribe_url(self, tracking_id: str) -> str:
        """Generate unsubscribe URL"""
        return f"http://{self.tracking_domain}/api/v1/email/unsubscribe/{tracking_id}"
    
    def add_tracking_to_html(self, html_content: str, tracking_id: str) -> str:
        """Add tracking pixel and click tracking to HTML content"""
        if not self.tracking_enabled:
            return html_content
        
        # Add tracking pixel (1x1 transparent image)
        tracking_pixel = f'<img src="{self.get_tracking_pixel_url(tracking_id)}" width="1" height="1" style="display:none;" />'
        
        # Add tracking pixel before closing body tag
        if "</body>" in html_content:
            html_content = html_content.replace("</body>", f"{tracking_pixel}</body>")
        else:
            html_content += tracking_pixel
        
        # Add click tracking to links
        html_content = self.add_click_tracking_to_links(html_content, tracking_id)
        
        return html_content
    
    def add_click_tracking_to_links(self, html_content: str, tracking_id: str) -> str:
        """Add click tracking to all links in HTML content"""
        def replace_link(match):
            original_url = match.group(1)
            if original_url.startswith("mailto:") or original_url.startswith("#"):
                return match.group(0)  # Don't track mailto or anchor links
            
            tracked_url = f"http://{self.tracking_domain}/api/v1/email/track/click/{tracking_id}?url={original_url}"
            return f'href="{tracked_url}"'
        
        # Replace href attributes with tracking URLs
        pattern = r'href="([^"]+)"'
        return re.sub(pattern, replace_link, html_content)
    
    async def send_email_async(
        self,
        to_email: str,
        to_name: str,
        subject: str,
        html_content: Optional[str] = None,
        text_content: Optional[str] = None,
        tracking_id: Optional[str] = None,
        reply_to: Optional[str] = None,
        attachments: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """Send email asynchronously using aiosmtplib"""
        try:
            # Create message
            message = MIMEMultipart("alternative")
            message["Subject"] = subject
            message["From"] = f"{self.from_name} <{self.from_address}>"
            message["To"] = f"{to_name} <{to_email}>" if to_name else to_email
            message["Reply-To"] = reply_to or self.reply_to
            
            # Add tracking ID to headers for debugging
            if tracking_id:
                message["X-Tracking-ID"] = tracking_id
            
            # Add text content
            if text_content:
                text_part = MIMEText(text_content, "plain")
                message.attach(text_part)
            
            # Add HTML content with tracking
            if html_content:
                if tracking_id:
                    html_content = self.add_tracking_to_html(html_content, tracking_id)
                html_part = MIMEText(html_content, "html")
                message.attach(html_part)
            
            # Add attachments
            if attachments:
                for attachment in attachments:
                    try:
                        with open(attachment['path'], 'rb') as f:
                            part = MIMEBase('application', 'octet-stream')
                            part.set_payload(f.read())
                        encoders.encode_base64(part)
                        part.add_header(
                            'Content-Disposition',
                            f"attachment; filename={attachment['filename']}"
                        )
                        message.attach(part)
                    except Exception as e:
                        print(f"Error attaching file {attachment.get('filename', 'unknown')}: {str(e)}")
            
            # Send email
            await aiosmtplib.send(
                message,
                hostname=self.smtp_host,
                port=self.smtp_port,
                username=self.smtp_username,
                password=self.smtp_password,
                use_tls=self.smtp_use_tls,
                start_tls=self.smtp_use_tls and not self.smtp_use_ssl
            )
            
            return {
                "success": True,
                "message_id": message.get("Message-ID"),
                "timestamp": datetime.now(timezone.utc)
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "timestamp": datetime.now(timezone.utc)
            }
    
    def send_email_sync(
        self,
        to_email: str,
        to_name: str,
        subject: str,
        html_content: Optional[str] = None,
        text_content: Optional[str] = None,
        tracking_id: Optional[str] = None,
        reply_to: Optional[str] = None,
        attachments: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """Send email synchronously using smtplib"""
        try:
            # Create message
            message = MIMEMultipart("alternative")
            message["Subject"] = subject
            message["From"] = f"{self.from_name} <{self.from_address}>"
            message["To"] = f"{to_name} <{to_email}>" if to_name else to_email
            message["Reply-To"] = reply_to or self.reply_to
            
            # Add tracking ID to headers
            if tracking_id:
                message["X-Tracking-ID"] = tracking_id
            
            # Add text content
            if text_content:
                text_part = MIMEText(text_content, "plain")
                message.attach(text_part)
            
            # Add HTML content with tracking
            if html_content:
                if tracking_id:
                    html_content = self.add_tracking_to_html(html_content, tracking_id)
                html_part = MIMEText(html_content, "html")
                message.attach(html_part)
            
            # Add attachments
            if attachments:
                for attachment in attachments:
                    try:
                        with open(attachment['path'], 'rb') as f:
                            part = MIMEBase('application', 'octet-stream')
                            part.set_payload(f.read())
                        encoders.encode_base64(part)
                        part.add_header(
                            'Content-Disposition',
                            f"attachment; filename={attachment['filename']}"
                        )
                        message.attach(part)
                    except Exception as e:
                        print(f"Error attaching file {attachment.get('filename', 'unknown')}: {str(e)}")
            
            # Create SMTP connection
            if self.smtp_use_ssl:
                context = ssl.create_default_context()
                server = smtplib.SMTP_SSL(self.smtp_host, self.smtp_port, context=context)
            else:
                server = smtplib.SMTP(self.smtp_host, self.smtp_port)
                if self.smtp_use_tls:
                    server.starttls()
            
            # Login and send
            server.login(self.smtp_username, self.smtp_password)
            text = message.as_string()
            server.sendmail(self.from_address, to_email, text)
            server.quit()
            
            return {
                "success": True,
                "message_id": message.get("Message-ID"),
                "timestamp": datetime.now(timezone.utc)
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "timestamp": datetime.now(timezone.utc)
            }
    
    def test_email_connection(self) -> Dict[str, Any]:
        """Test email server connection"""
        try:
            if self.smtp_use_ssl:
                context = ssl.create_default_context()
                server = smtplib.SMTP_SSL(self.smtp_host, self.smtp_port, context=context)
            else:
                server = smtplib.SMTP(self.smtp_host, self.smtp_port)
                if self.smtp_use_tls:
                    server.starttls()
            
            server.login(self.smtp_username, self.smtp_password)
            server.quit()
            
            return {
                "success": True,
                "message": "Email connection successful"
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def add_tracking_pixel(self, html_content: str, tracking_id: str) -> str:
        """
        Add tracking pixel to HTML email content
        
        Args:
            html_content: HTML email content
            tracking_id: Unique tracking ID for this email
            
        Returns:
            HTML content with tracking pixel added
        """
        if not self.tracking_enabled or not self.tracking_domain:
            return html_content
        
        # Create tracking pixel URL
        tracking_url = f"{self.tracking_domain}/api/v1/email-tracking/pixel/{tracking_id}.gif"
        
        # Tracking pixel HTML (1x1 transparent GIF)
        tracking_pixel = f'<img src="{tracking_url}" width="1" height="1" alt="" style="display:none;" />'
        
        # Try to add pixel before closing </body> tag
        if '</body>' in html_content.lower():
            html_content = re.sub(
                r'</body>',
                f'{tracking_pixel}</body>',
                html_content,
                flags=re.IGNORECASE
            )
        else:
            # If no </body> tag, append to end
            html_content += tracking_pixel
        
        return html_content
    
    def wrap_links_with_tracking(self, html_content: str, tracking_id: str) -> str:
        """
        Wrap all links in HTML content with tracking URLs
        
        Args:
            html_content: HTML email content
            tracking_id: Unique tracking ID for this email
            
        Returns:
            HTML content with tracked links
        """
        if not self.tracking_enabled or not self.tracking_domain:
            return html_content
        
        # Regular expression to find all <a href="..."> tags
        link_pattern = r'<a\s+(?:[^>]*?\s+)?href="([^"]*)"'
        
        def replace_link(match):
            original_url = match.group(1)
            
            # Skip if it's already a tracking URL or a special URL
            if (original_url.startswith(self.tracking_domain) or 
                original_url.startswith('mailto:') or 
                original_url.startswith('#') or
                original_url.startswith('tel:')):
                return match.group(0)
            
            # Create tracking URL
            import urllib.parse
            encoded_url = urllib.parse.quote(original_url, safe='')
            tracking_url = f"{self.tracking_domain}/api/v1/email-tracking/click/{tracking_id}?url={encoded_url}"
            
            # Replace the href attribute
            return match.group(0).replace(f'href="{original_url}"', f'href="{tracking_url}"')
        
        # Replace all links
        tracked_html = re.sub(link_pattern, replace_link, html_content)
        
        return tracked_html
    
    def prepare_tracked_email(
        self, 
        html_content: str, 
        text_content: Optional[str],
        tracking_id: str
    ) -> tuple[str, Optional[str]]:
        """
        Prepare email content with tracking pixel and link tracking
        
        Args:
            html_content: HTML email content
            text_content: Plain text email content
            tracking_id: Unique tracking ID
            
        Returns:
            Tuple of (tracked_html, text_content)
        """
        if html_content and self.tracking_enabled:
            # Add tracking pixel
            html_content = self.add_tracking_pixel(html_content, tracking_id)
            
            # Wrap links with tracking
            html_content = self.wrap_links_with_tracking(html_content, tracking_id)
        
        return html_content, text_content
    
    def generate_unsubscribe_link(self, tracking_id: str) -> str:
        """
        Generate unsubscribe link for email
        
        Args:
            tracking_id: Unique tracking ID
            
        Returns:
            Unsubscribe URL
        """
        return f"{self.tracking_domain}/api/v1/email-tracking/unsubscribe/{tracking_id}"
    
    def add_unsubscribe_footer(self, html_content: str, tracking_id: str) -> str:
        """
        Add unsubscribe link to email footer
        
        Args:
            html_content: HTML email content
            tracking_id: Unique tracking ID
            
        Returns:
            HTML content with unsubscribe footer
        """
        unsubscribe_url = self.generate_unsubscribe_link(tracking_id)
        
        footer_html = f'''
        <div style="margin-top: 40px; padding-top: 20px; border-top: 1px solid #e5e7eb; text-align: center; font-size: 12px; color: #6b7280;">
            <p>If you no longer wish to receive these emails, you can <a href="{unsubscribe_url}" style="color: #3b82f6; text-decoration: underline;">unsubscribe here</a>.</p>
        </div>
        '''
        
        # Try to add footer before closing </body> tag
        if '</body>' in html_content.lower():
            html_content = re.sub(
                r'</body>',
                f'{footer_html}</body>',
                html_content,
                flags=re.IGNORECASE
            )
        else:
            # If no </body> tag, append to end
            html_content += footer_html
        
        return html_content


# NOTE: EmailService now requires a user parameter with SMTP settings
# No global instance can be created. Create instances per-user:
# email_service = EmailService(user=current_user)

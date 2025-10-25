"""
Enhanced Email Service
Supports individual SMTP per user, email queue, and HTML templates
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta, timezone
from typing import Optional
from sqlalchemy.orm import Session
from app.models.user import User
from app.models.email_queue import EmailQueue
from app.core.config import settings
from app.core.encryption import decrypt_password, is_encrypted
import logging

logger = logging.getLogger(__name__)


class EnhancedEmailService:
    """Enhanced email service with queue and individual SMTP support"""
    
    @staticmethod
    def send_with_user_smtp(
        user: User,
        to_email: str,
        subject: str,
        body: str,
        html_body: Optional[str] = None
    ) -> bool:
        """
        Send email using specific user's SMTP configuration
        
        Args:
            user: User with SMTP configuration
            to_email: Recipient email
            subject: Email subject
            body: Plain text body
            html_body: Optional HTML body
            
        Returns:
            True if sent successfully, False otherwise
        """
        try:
            # Validate user has SMTP configured
            if not user.smtp_host or not user.smtp_username or not user.smtp_password:
                logger.error(f"User {user.email} does not have SMTP configured")
                return False
            
            # Decrypt password if encrypted
            smtp_password = user.smtp_password
            if is_encrypted(smtp_password):
                smtp_password = decrypt_password(smtp_password)
                if not smtp_password:
                    logger.error(f"Failed to decrypt SMTP password for {user.email}")
                    return False
            
            # Create message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = f"{user.email_from_name or user.first_name or 'Oyi'} <{user.email_from_address or user.email}>"
            msg['To'] = to_email
            
            # Attach plain text
            msg.attach(MIMEText(body, 'plain'))
            
            # Attach HTML if provided
            if html_body:
                msg.attach(MIMEText(html_body, 'html'))
            
            # Send via user's SMTP
            if user.smtp_use_ssl:
                server = smtplib.SMTP_SSL(user.smtp_host, user.smtp_port or 465, timeout=30)
            else:
                server = smtplib.SMTP(user.smtp_host, user.smtp_port or 587, timeout=30)
                if user.smtp_use_tls:
                    server.starttls()
            
            # Use decrypted password for login
            server.login(user.smtp_username, smtp_password)
            server.send_message(msg)
            server.quit()
            
            logger.info(f"✅ Email sent via {user.email}'s SMTP to {to_email}")
            return True
            
        except smtplib.SMTPAuthenticationError as e:
            logger.error(f"❌ SMTP authentication failed for {user.email}: {e}")
            return False
        except smtplib.SMTPException as e:
            logger.error(f"❌ SMTP error for {user.email}: {e}")
            return False
        except Exception as e:
            logger.error(f"❌ Email sending failed for {user.email}: {e}")
            return False
    
    @staticmethod
    def send_with_system_smtp(
        to_email: str,
        subject: str,
        body: str,
        html_body: Optional[str] = None,
        from_address: str = None,
        from_name: str = "Oyi Drive"
    ) -> bool:
        """
        Send email using dedicated system SMTP (admin@sics.co.za)
        Used for: Package requests, notifications, system emails
        
        Args:
            to_email: Recipient email
            subject: Email subject
            body: Plain text body
            html_body: Optional HTML body
            from_address: From email address
            from_name: From name
            
        Returns:
            True if sent successfully, False otherwise
        """
        # Use system SMTP credentials from config
        SYSTEM_SMTP_HOST = settings.SYSTEM_SMTP_HOST
        SYSTEM_SMTP_PORT = settings.SYSTEM_SMTP_PORT
        SYSTEM_SMTP_USERNAME = settings.SYSTEM_SMTP_USERNAME
        SYSTEM_SMTP_PASSWORD = settings.SYSTEM_SMTP_PASSWORD
        SYSTEM_USE_TLS = settings.SYSTEM_SMTP_USE_TLS
        
        try:
            # Use configured system email if not provided
            if from_address is None:
                from_address = settings.EMAIL_FROM_ADDRESS
            
            # Create message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = f"{from_name} <{from_address}>"
            msg['To'] = to_email
            
            # Attach bodies
            msg.attach(MIMEText(body, 'plain'))
            if html_body:
                msg.attach(MIMEText(html_body, 'html'))
            
            # Send via dedicated system SMTP
            with smtplib.SMTP(SYSTEM_SMTP_HOST, SYSTEM_SMTP_PORT, timeout=30) as server:
                if SYSTEM_USE_TLS:
                    server.starttls()
                server.login(SYSTEM_SMTP_USERNAME, SYSTEM_SMTP_PASSWORD)
                server.send_message(msg)
            
            logger.info(f"✅ Email sent via system SMTP to {to_email}")
            return True
            
        except smtplib.SMTPAuthenticationError as e:
            logger.error(f"❌ System SMTP authentication failed: {e}")
            return False
        except Exception as e:
            logger.error(f"❌ System email sending failed: {e}")
            return False
    
    @staticmethod
    def queue_email(
        db: Session,
        to_email: str,
        subject: str,
        body: str,
        html_body: Optional[str] = None,
        smtp_user_id: Optional[int] = None,
        use_system_smtp: bool = False,
        priority: int = 5,
        scheduled_for: Optional[datetime] = None
    ) -> EmailQueue:
        """
        Add email to queue for async processing
        
        Args:
            db: Database session
            to_email: Recipient email
            subject: Email subject
            body: Plain text body
            html_body: Optional HTML body
            smtp_user_id: User ID whose SMTP to use (if not using system)
            use_system_smtp: Use system SMTP instead of user's
            priority: Priority (lower = higher priority, default 5)
            scheduled_for: When to send (default: immediately)
            
        Returns:
            Created EmailQueue record
        """
        email_queue = EmailQueue(
            to_email=to_email,
            subject=subject,
            body=body,
            html_body=html_body,
            smtp_user_id=smtp_user_id,
            use_system_smtp=use_system_smtp,
            status="pending",
            priority=priority,
            scheduled_for=scheduled_for or datetime.now(timezone.utc)
        )
        
        db.add(email_queue)
        db.commit()
        db.refresh(email_queue)
        
        logger.info(f"📬 Email queued (ID: {email_queue.id}) to {to_email}")
        return email_queue
    
    @staticmethod
    def process_email_queue(db: Session, max_emails: int = 50) -> dict:
        """
        Process pending emails in the queue
        
        Args:
            db: Database session
            max_emails: Maximum number of emails to process
            
        Returns:
            Dict with processing stats
        """
        # Get pending emails (ordered by priority, then scheduled time)
        pending_emails = db.query(EmailQueue).filter(
            EmailQueue.status == "pending",
            EmailQueue.scheduled_for <= datetime.now(timezone.utc),
            EmailQueue.attempts < EmailQueue.max_attempts
        ).order_by(
            EmailQueue.priority.asc(),
            EmailQueue.scheduled_for.asc()
        ).limit(max_emails).all()
        
        stats = {
            "processed": 0,
            "sent": 0,
            "failed": 0,
            "skipped": 0
        }
        
        for email in pending_emails:
            stats["processed"] += 1
            email.attempts += 1
            
            try:
                # Determine which SMTP to use
                success = False
                
                if email.use_system_smtp:
                    # Use system SMTP
                    success = EnhancedEmailService.send_with_system_smtp(
                        to_email=email.to_email,
                        subject=email.subject,
                        body=email.body,
                        html_body=email.html_body
                    )
                elif email.smtp_user_id:
                    # Use user's SMTP
                    user = db.query(User).filter(User.id == email.smtp_user_id).first()
                    if user:
                        success = EnhancedEmailService.send_with_user_smtp(
                            user=user,
                            to_email=email.to_email,
                            subject=email.subject,
                            body=email.body,
                            html_body=email.html_body
                        )
                    else:
                        email.last_error = f"User {email.smtp_user_id} not found"
                        stats["failed"] += 1
                else:
                    email.last_error = "No SMTP configuration specified"
                    stats["failed"] += 1
                
                if success:
                    # Mark as sent
                    email.status = "sent"
                    email.sent_at = datetime.now(timezone.utc)
                    stats["sent"] += 1
                else:
                    # Check if should retry
                    if email.attempts >= email.max_attempts:
                        email.status = "failed"
                        stats["failed"] += 1
                    else:
                        # Schedule retry with exponential backoff
                        email.status = "retrying"
                        delay_minutes = 5 * (2 ** (email.attempts - 1))  # 5, 10, 20 minutes
                        email.next_retry_at = datetime.now(timezone.utc) + timedelta(minutes=delay_minutes)
                        stats["failed"] += 1
                
                db.commit()
                
            except Exception as e:
                logger.error(f"Error processing email queue item {email.id}: {e}")
                email.last_error = str(e)
                email.status = "failed" if email.attempts >= email.max_attempts else "retrying"
                db.commit()
                stats["failed"] += 1
        
        logger.info(f"📊 Queue processing complete: {stats}")
        return stats

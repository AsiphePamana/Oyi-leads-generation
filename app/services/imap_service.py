"""
IMAP Service for Email Response Polling
Automatically check inbox for email responses
"""

import imaplib
import email
from email.header import decode_header
from typing import Dict, Any, List, Optional
import logging
from datetime import datetime, timedelta
import re

from app.core.config import settings

logger = logging.getLogger(__name__)


class IMAPService:
    """Service for polling email responses via IMAP"""
    
    def __init__(self, host: str = None, port: int = None, username: str = None, 
                 password: str = None, use_ssl: bool = None):
        """
        Initialize IMAP service
        
        Args:
            host: IMAP host (defaults to settings)
            port: IMAP port (defaults to settings)
            username: IMAP username (defaults to settings)
            password: IMAP password (defaults to settings)
            use_ssl: Use SSL connection (defaults to settings)
        """
        self.host = host or settings.IMAP_HOST
        self.port = port or settings.IMAP_PORT
        self.username = username or settings.IMAP_USERNAME
        self.password = password or settings.IMAP_PASSWORD
        self.use_ssl = use_ssl if use_ssl is not None else settings.IMAP_USE_SSL
        self.connection = None
    
    def is_available(self) -> bool:
        """Check if IMAP is configured"""
        return bool(self.host and self.username and self.password)
    
    @classmethod
    def from_user(cls, user):
        """
        Create IMAP service instance from user's credentials
        
        Args:
            user: User model instance with IMAP credentials
            
        Returns:
            IMAPService instance configured for the user
        """
        if not user.imap_host or not user.imap_username or not user.imap_password:
            # Fall back to global settings if user doesn't have IMAP configured
            return cls()
        
        return cls(
            host=user.imap_host,
            port=user.imap_port or 993,
            username=user.imap_username,
            password=user.imap_password,
            use_ssl=user.imap_use_ssl if user.imap_use_ssl is not None else True
        )
    
    def connect(self) -> bool:
        """
        Connect to IMAP server
        
        Returns:
            True if connection successful
        """
        if not self.is_available():
            logger.error("IMAP not configured")
            return False
        
        try:
            if self.use_ssl:
                self.connection = imaplib.IMAP4_SSL(self.host, self.port)
            else:
                self.connection = imaplib.IMAP4(self.host, self.port)
            
            # Login
            self.connection.login(self.username, self.password)
            logger.info(f"Connected to IMAP server: {self.host}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to connect to IMAP: {e}")
            self.connection = None
            return False
    
    def disconnect(self):
        """Disconnect from IMAP server"""
        if self.connection:
            try:
                self.connection.logout()
                logger.info("Disconnected from IMAP server")
            except Exception as e:
                logger.error(f"Error disconnecting from IMAP: {e}")
            finally:
                self.connection = None
    
    def fetch_unread_emails(
        self,
        folder: str = "INBOX",
        since_date: Optional[datetime] = None,
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """
        Fetch unread emails from inbox
        
        Args:
            folder: IMAP folder to check (default: INBOX)
            since_date: Only fetch emails after this date
            limit: Maximum number of emails to fetch
            
        Returns:
            List of email dictionaries
        """
        if not self.connect():
            return []
        
        try:
            # Select mailbox
            self.connection.select(folder)
            
            # Build search criteria
            if since_date:
                date_str = since_date.strftime("%d-%b-%Y")
                search_criteria = f'(UNSEEN SINCE {date_str})'
            else:
                search_criteria = '(UNSEEN)'
            
            # Search for emails
            status, messages = self.connection.search(None, search_criteria)
            
            if status != 'OK':
                logger.error(f"Failed to search emails: {status}")
                return []
            
            email_ids = messages[0].split()
            
            if not email_ids:
                logger.info("No unread emails found")
                return []
            
            # Limit number of emails
            email_ids = email_ids[-limit:] if len(email_ids) > limit else email_ids
            
            emails = []
            
            for email_id in email_ids:
                try:
                    email_data = self._fetch_email(email_id)
                    if email_data:
                        emails.append(email_data)
                except Exception as e:
                    logger.error(f"Error fetching email {email_id}: {e}")
                    continue
            
            logger.info(f"Fetched {len(emails)} unread emails")
            return emails
            
        except Exception as e:
            logger.error(f"Error fetching unread emails: {e}")
            return []
        
        finally:
            self.disconnect()
    
    def _fetch_email(self, email_id: bytes) -> Optional[Dict[str, Any]]:
        """
        Fetch and parse a single email
        
        Args:
            email_id: Email ID to fetch
            
        Returns:
            Email data dictionary
        """
        try:
            # Fetch email
            status, msg_data = self.connection.fetch(email_id, '(RFC822)')
            
            if status != 'OK':
                return None
            
            # Parse email
            raw_email = msg_data[0][1]
            email_message = email.message_from_bytes(raw_email)
            
            # Extract headers
            subject = self._decode_header(email_message.get('Subject', ''))
            from_email = self._parse_email_address(email_message.get('From', ''))
            to_email = self._parse_email_address(email_message.get('To', ''))
            date_str = email_message.get('Date', '')
            message_id = email_message.get('Message-ID', '')
            in_reply_to = email_message.get('In-Reply-To', '')
            references = email_message.get('References', '')
            
            # Extract body
            body_text = self._extract_body(email_message)
            
            # Parse date
            email_date = self._parse_date(date_str)
            
            return {
                'email_id': email_id.decode(),
                'message_id': message_id,
                'subject': subject,
                'from_email': from_email,
                'to_email': to_email,
                'date': email_date,
                'body': body_text,
                'in_reply_to': in_reply_to,
                'references': references,
                'is_reply': bool(in_reply_to or references)
            }
            
        except Exception as e:
            logger.error(f"Error parsing email: {e}")
            return None
    
    def _decode_header(self, header: str) -> str:
        """Decode email header"""
        if not header:
            return ""
        
        try:
            decoded_parts = decode_header(header)
            decoded_str = ""
            
            for part, encoding in decoded_parts:
                if isinstance(part, bytes):
                    decoded_str += part.decode(encoding or 'utf-8', errors='ignore')
                else:
                    decoded_str += part
            
            return decoded_str.strip()
            
        except Exception as e:
            logger.error(f"Error decoding header: {e}")
            return str(header)
    
    def _parse_email_address(self, address_str: str) -> str:
        """Extract email address from header"""
        if not address_str:
            return ""
        
        # Extract email from "Name <email@example.com>" format
        match = re.search(r'<(.+?)>', address_str)
        if match:
            return match.group(1).strip()
        
        # Or just return the string if it's already an email
        return address_str.strip()
    
    def _extract_body(self, email_message) -> str:
        """Extract email body text"""
        body = ""
        
        try:
            if email_message.is_multipart():
                # Iterate through email parts
                for part in email_message.walk():
                    content_type = part.get_content_type()
                    content_disposition = str(part.get("Content-Disposition", ""))
                    
                    # Skip attachments
                    if "attachment" in content_disposition:
                        continue
                    
                    # Get text/plain or text/html
                    if content_type == "text/plain":
                        try:
                            body = part.get_payload(decode=True).decode('utf-8', errors='ignore')
                            break  # Prefer plain text
                        except Exception:
                            continue
                    elif content_type == "text/html" and not body:
                        try:
                            html_body = part.get_payload(decode=True).decode('utf-8', errors='ignore')
                            # Strip HTML tags (basic)
                            body = re.sub(r'<[^>]+>', '', html_body)
                        except Exception:
                            continue
            else:
                # Not multipart
                try:
                    body = email_message.get_payload(decode=True).decode('utf-8', errors='ignore')
                except Exception:
                    body = str(email_message.get_payload())
            
            # Clean up body
            body = self._clean_body(body)
            
        except Exception as e:
            logger.error(f"Error extracting email body: {e}")
        
        return body
    
    def _clean_body(self, body: str) -> str:
        """Clean up email body text"""
        if not body:
            return ""
        
        # Remove excessive whitespace
        body = re.sub(r'\n\s*\n', '\n\n', body)
        body = re.sub(r' +', ' ', body)
        
        # Remove email signatures (common patterns)
        # This is basic - could be improved
        signature_patterns = [
            r'\n--\s*\n.*',  # Standard signature delimiter
            r'\nSent from my .*',
            r'\nGet Outlook for .*',
        ]
        
        for pattern in signature_patterns:
            body = re.sub(pattern, '', body, flags=re.DOTALL | re.IGNORECASE)
        
        return body.strip()
    
    def _parse_date(self, date_str: str) -> Optional[datetime]:
        """Parse email date string"""
        if not date_str:
            return None
        
        try:
            from email.utils import parsedate_to_datetime
            return parsedate_to_datetime(date_str)
        except Exception as e:
            logger.error(f"Error parsing date '{date_str}': {e}")
            return None
    
    def mark_as_read(self, email_id: str, folder: str = "INBOX") -> bool:
        """
        Mark email as read
        
        Args:
            email_id: Email ID to mark
            folder: IMAP folder
            
        Returns:
            True if successful
        """
        if not self.connect():
            return False
        
        try:
            self.connection.select(folder)
            self.connection.store(email_id.encode(), '+FLAGS', '\\Seen')
            logger.info(f"Marked email {email_id} as read")
            return True
            
        except Exception as e:
            logger.error(f"Error marking email as read: {e}")
            return False
        
        finally:
            self.disconnect()
    
    def find_original_email(
        self,
        reply_email: Dict[str, Any],
        sent_emails: List[Dict[str, Any]]
    ) -> Optional[Dict[str, Any]]:
        """
        Find the original email that this is a reply to
        
        Args:
            reply_email: The reply email data
            sent_emails: List of sent emails to match against
            
        Returns:
            Original email data if found
        """
        # Check In-Reply-To header
        if reply_email.get('in_reply_to'):
            for sent_email in sent_emails:
                if sent_email.get('message_id') == reply_email['in_reply_to']:
                    return sent_email
        
        # Check References header
        if reply_email.get('references'):
            references = reply_email['references'].split()
            for ref in references:
                for sent_email in sent_emails:
                    if sent_email.get('message_id') == ref:
                        return sent_email
        
        # Fallback: Match by subject (remove Re:, Fwd:, etc.)
        reply_subject = self._normalize_subject(reply_email.get('subject', ''))
        
        for sent_email in sent_emails:
            sent_subject = self._normalize_subject(sent_email.get('subject', ''))
            if reply_subject == sent_subject:
                return sent_email
        
        return None
    
    def _normalize_subject(self, subject: str) -> str:
        """Normalize email subject for matching"""
        if not subject:
            return ""
        
        # Remove Re:, Fwd:, etc.
        subject = re.sub(r'^(Re|Fwd|Fw):\s*', '', subject, flags=re.IGNORECASE)
        
        # Remove extra whitespace
        subject = ' '.join(subject.split())
        
        return subject.lower().strip()
    
    def test_connection(self) -> Dict[str, Any]:
        """
        Test IMAP connection
        
        Returns:
            Connection test results
        """
        if not self.is_available():
            return {
                "success": False,
                "error": "IMAP not configured"
            }
        
        try:
            if self.connect():
                # Try to list folders
                status, folders = self.connection.list()
                
                self.disconnect()
                
                return {
                    "success": True,
                    "message": "IMAP connection successful",
                    "host": self.host,
                    "username": self.username,
                    "folders_count": len(folders) if folders else 0
                }
            else:
                return {
                    "success": False,
                    "error": "Failed to connect to IMAP server"
                }
                
        except Exception as e:
            return {
                "success": False,
                "error": f"IMAP connection test failed: {str(e)}"
            }


# Create singleton instance
imap_service = IMAPService()

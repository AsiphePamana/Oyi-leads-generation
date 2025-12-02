"""
WHOIS/DNS Mining Module - FREE email extraction from domain records
Extracts business contact emails from:
1. WHOIS domain registration records
2. DNS TXT records
3. SSL Certificate information
"""

import logging
import socket
import ssl
import asyncio
from typing import List, Optional, Dict, Any
from urllib.parse import urlparse

import dns.resolver

# Configure logging
logger = logging.getLogger(__name__)

# Optional import for WHOIS lookup
try:
    import whois
    WHOIS_AVAILABLE = True
except ImportError:
    WHOIS_AVAILABLE = False
    logger.debug("Python-whois not available - using limited WHOIS functionality")

# Optional import for SSL certificate parsing
try:
    from cryptography import x509
    from cryptography.hazmat.backends import default_backend
    from cryptography.x509.oid import NameOID
    CRYPTOGRAPHY_AVAILABLE = True
except ImportError:
    CRYPTOGRAPHY_AVAILABLE = False
    logger.debug("Cryptography module not available - using limited SSL functionality")


class WhoisDnsMiner:
    """
    Mine WHOIS, DNS and SSL certificate records for business contact emails - COMPLETELY FREE
    No API costs, no rate limits, no subscriptions
    """
    
    def __init__(self, email_validator):
        """Initialize with email validator service"""
        self.email_validator = email_validator
    
    def extract_domain_from_website(self, website: str) -> Optional[str]:
        """
        Extract clean domain from website URL
        """
        try:
            # Add protocol if missing
            if not website.startswith(('http://', 'https://')):
                website = 'https://' + website
            
            parsed = urlparse(website)
            domain = parsed.netloc.lower()
            
            # Remove www. prefix
            domain = domain.replace('www.', '')
            
            return domain if domain else None
            
        except Exception as e:
            logger.debug(f"Error extracting domain from {website}: {e}")
            return None
    
    async def mine_records(self, business_name: str, website: str) -> Optional[str]:
        """
        Mine WHOIS/DNS/SSL records for business contact emails
        Main entry point for the mining operation
        
        Args:
            business_name: Name of the business
            website: Website URL to extract domain from
            
        Returns:
            Email address if found, None otherwise
        """
        try:
            domain = self.extract_domain_from_website(website)
            if not domain:
                logger.debug(f"Could not extract domain from {website}")
                return None
            
            logger.info(f"  → Mining WHOIS/DNS records for domain: {domain}")
            
            # Try different methods to find emails
            methods = [
                self._get_whois_emails,
                self._get_dns_txt_emails,
                self._get_ssl_cert_emails
            ]
            
            for method in methods:
                try:
                    emails = await method(domain, business_name)
                    if emails:
                        # Validate and return first business-related email
                        for email in emails:
                            if self._is_business_related_email(email, business_name, domain):
                                logger.info(f"  ✅ Found email in records: {email}")
                                return email
                except Exception as e:
                    logger.debug(f"  ⚠️ Error with method {method.__name__}: {e}")
                    continue
            
            logger.debug(f"No email found in WHOIS/DNS records for {domain}")
            return None
            
        except Exception as e:
            logger.debug(f"Error in WHOIS/DNS mining: {e}")
            return None
    
    def _is_business_related_email(self, email: str, business_name: str, domain: str) -> bool:
        """
        Check if an email is likely related to the business
        """
        try:
            email_lower = email.lower()
            business_name_lower = business_name.lower()
            domain_lower = domain.lower()
            
            # Accept if email domain matches website domain
            email_domain = email.split('@')[1].lower() if '@' in email else ''
            if email_domain == domain_lower:
                return True
            
            # Skip obvious generic domains unless they contain business name
            email_local = email.split('@')[0].lower() if '@' in email else ''
            
            # Clean business name for comparison
            clean_business = business_name_lower.replace(' ', '').replace('-', '').replace('&', 'and')
            business_words = clean_business.split()
            
            # Generic domains need stronger business relation
            generic_domains = ['gmail.com', 'yahoo.com', 'hotmail.com', 'outlook.com']
            if email_domain in generic_domains:
                # Only accept if email local part contains business name
                for word in business_words:
                    if len(word) > 3 and word in email_local:
                        return True
                return False
            
            # Check for common business email patterns
            business_patterns = ['info@', 'contact@', 'hello@', 'sales@', 'support@', 
                               'admin@', 'office@', 'mail@', 'team@', 'help@']
            if any(pattern in email_lower for pattern in business_patterns):
                return True
                
            # Check if domain matches business name
            for word in business_words:
                if len(word) > 3 and word in email_domain:
                    return True
            
            return True  # More permissive for WHOIS/DNS sources
            
        except Exception as e:
            logger.debug(f"Error checking business email relation: {e}")
            return True  # Default to accepting if we can't determine
    
    async def _get_whois_emails(self, domain: str, business_name: str) -> List[str]:
        """
        Get emails from WHOIS records - COMPLETELY FREE
        """
        emails = []
        
        # Method 1: Using python-whois if available
        if WHOIS_AVAILABLE:
            try:
                logger.debug(f"  → Checking WHOIS data for {domain}")
                domain_info = whois.whois(domain)
                
                if hasattr(domain_info, 'emails') and domain_info.emails:
                    # WHOIS can return string or list for emails
                    if isinstance(domain_info.emails, str):
                        emails.append(domain_info.emails)
                    else:
                        emails.extend(domain_info.emails)
                    
                    logger.debug(f"  → Found {len(emails)} emails in WHOIS data")
            except Exception as e:
                logger.debug(f"  ⚠️ WHOIS lookup error: {e}")
        
        # Method 2: Using command line whois as fallback
        if not emails:
            try:
                import subprocess
                result = await asyncio.create_subprocess_exec(
                    'whois', domain,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE
                )
                stdout, stderr = await result.communicate()
                
                if stdout:
                    whois_text = stdout.decode('utf-8', errors='ignore')
                    # Extract emails from text
                    text_emails = self.email_validator.extract_emails_from_text(whois_text)
                    emails.extend(text_emails)
                    logger.debug(f"  → Found {len(emails)} emails via command line whois")
            except Exception as e:
                logger.debug(f"  ⚠️ Command line WHOIS error: {e}")
        
        # Validate emails
        valid_emails = []
        for email in emails:
            if email and '@' in email:
                validation = self.email_validator.validate_email_syntax(email)
                if validation['valid']:
                    valid_emails.append(validation['email'])
        
        return valid_emails
    
    async def _get_dns_txt_emails(self, domain: str, business_name: str) -> List[str]:
        """
        Get emails from DNS TXT records - COMPLETELY FREE
        """
        emails = []
        
        try:
            # Check common DNS prefixes
            prefixes = ['', 'www.', '_dmarc.', '_spf.', 'mail.']
            
            for prefix in prefixes:
                try:
                    full_domain = f"{prefix}{domain}"
                    logger.debug(f"  → Checking DNS TXT records for {full_domain}")
                    
                    # Get TXT records
                    txt_records = dns.resolver.resolve(full_domain, 'TXT')
                    
                    for record in txt_records:
                        record_text = str(record.strings)
                        # Extract emails from text
                        text_emails = self.email_validator.extract_emails_from_text(record_text)
                        emails.extend(text_emails)
                    
                except Exception as e:
                    logger.debug(f"  ⚠️ DNS TXT error for {prefix}{domain}: {e}")
                    continue
            
            # Also check MX records for email domains
            try:
                mx_records = dns.resolver.resolve(domain, 'MX')
                for record in mx_records:
                    mx_host = str(record.exchange).rstrip('.')
                    if mx_host:
                        # Common email pattern for domain with own mail server
                        postmaster_email = f"postmaster@{domain}"
                        emails.append(postmaster_email)
            except Exception as e:
                logger.debug(f"  ⚠️ DNS MX error: {e}")
            
            logger.debug(f"  → Found {len(emails)} emails in DNS records")
            
        except Exception as e:
            logger.debug(f"  ⚠️ DNS records error: {e}")
        
        # Validate emails
        valid_emails = []
        for email in emails:
            if email and '@' in email:
                validation = self.email_validator.validate_email_syntax(email)
                if validation['valid']:
                    valid_emails.append(validation['email'])
        
        return valid_emails
    
    async def _get_ssl_cert_emails(self, domain: str, business_name: str) -> List[str]:
        """
        Get emails from SSL certificate - COMPLETELY FREE
        """
        emails = []
        
        try:
            logger.debug(f"  → Checking SSL certificate for {domain}")
            
            # Get SSL certificate
            context = ssl.create_default_context()
            context.check_hostname = False
            context.verify_mode = ssl.CERT_NONE
            
            try:
                with socket.create_connection((domain, 443), timeout=10) as sock:
                    with context.wrap_socket(sock, server_hostname=domain) as ssock:
                        cert = ssock.getpeercert(binary_form=True)
                        if not cert:
                            return []
                        
                        # Parse certificate
                        if CRYPTOGRAPHY_AVAILABLE:
                            cert_obj = x509.load_der_x509_certificate(cert, default_backend())
                            
                            # Extract email from Subject Alternative Name
                            try:
                                san = cert_obj.extensions.get_extension_for_oid(x509.ExtensionOID.SUBJECT_ALTERNATIVE_NAME)
                                for name in san.value:
                                    if isinstance(name, x509.RFC822Name):
                                        emails.append(str(name.value))
                            except x509.ExtensionNotFound:
                                pass
                            
                            # Extract email from Subject
                            subject = cert_obj.subject
                            for attr in subject:
                                if attr.oid == NameOID.EMAIL_ADDRESS:
                                    emails.append(str(attr.value))
                                    
                            logger.debug(f"  → Found {len(emails)} emails in SSL certificate")
                            
            except (ssl.SSLError, socket.error) as e:
                # Fall back to direct SSL connection
                try:
                    cert_text = ssl.get_server_certificate((domain, 443))
                    # Extract emails from text
                    text_emails = self.email_validator.extract_emails_from_text(cert_text)
                    emails.extend(text_emails)
                    logger.debug(f"  → Found {len(emails)} emails via direct SSL cert")
                except Exception as e2:
                    logger.debug(f"  ⚠️ SSL certificate extraction error: {e2}")
        except ImportError:
            logger.debug(f"  ⚠️ Cryptography module not available for SSL parsing")
            # Try direct SSL connection without cryptography
            try:
                cert_text = ssl.get_server_certificate((domain, 443))
                # Extract emails from text
                text_emails = self.email_validator.extract_emails_from_text(cert_text)
                emails.extend(text_emails)
                logger.debug(f"  → Found {len(emails)} emails via direct SSL cert")
            except Exception as e3:
                logger.debug(f"  ⚠️ Direct SSL certificate error: {e3}")
        except Exception as e:
            logger.debug(f"  ⚠️ SSL certificate error: {e}")
        
        # Validate emails
        valid_emails = []
        for email in emails:
            if email and '@' in email:
                validation = self.email_validator.validate_email_syntax(email)
                if validation['valid']:
                    valid_emails.append(validation['email'])
        
        return valid_emails

# Factory function to create a WhoisDnsMiner instance
def get_whois_dns_miner(email_validator=None):
    """
    Factory function to create a WhoisDnsMiner instance
    
    Args:
        email_validator: Email validator service instance
        
    Returns:
        WhoisDnsMiner instance
    """
    if not email_validator:
        # Try to import the email validator service
        try:
            from app.services.scraping.email_validator_service import get_email_validator_service
            email_validator = get_email_validator_service()
        except ImportError:
            raise ValueError("Email validator service is required")
    
    return WhoisDnsMiner(email_validator)

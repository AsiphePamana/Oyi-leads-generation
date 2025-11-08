"""
Email Validator Service
Validates email addresses without external API costs
"""

import re
import logging
from typing import Optional, Dict, Any
from email_validator import validate_email, EmailNotValidError

logger = logging.getLogger(__name__)


class EmailValidatorService:
    """
    Free email validation service using email-validator library
    No API costs, no rate limits!
    """
    
    def __init__(self):
        self.common_patterns = [
            # Common email patterns to try
            r'mailto:([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})',
            r'([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})',
            r'email[:\s]+([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})',
            r'contact[:\s]+([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})',
        ]
        
        # Common invalid/spam email patterns to exclude
        self.spam_patterns = [
            r'noreply',
            r'no-reply',
            r'donotreply',
            r'bounce',
            r'mailer-daemon',
            r'postmaster',
            r'example\.com',
            r'test\.com',
            r'sentry\.io',
        ]
    
    def validate_email_syntax(self, email: str) -> Dict[str, Any]:
        """
        Validate email syntax using email-validator library
        
        Args:
            email: Email address to validate
            
        Returns:
            Dict with validation result and details
        """
        if not email:
            return {
                "valid": False,
                "email": None,
                "reason": "Empty email"
            }
        
        try:
            # Normalize email
            email = email.strip().lower()
            
            # Check spam patterns
            if self._is_spam_email(email):
                return {
                    "valid": False,
                    "email": email,
                    "reason": "Spam/system email"
                }
            
            # Validate syntax
            validation = validate_email(email, check_deliverability=False)
            normalized_email = validation.normalized
            
            logger.info(f"✅ Email validation passed: {normalized_email}")
            
            return {
                "valid": True,
                "email": normalized_email,
                "original": email,
                "domain": validation.domain,
                "local_part": validation.local_part,
                "ascii_email": validation.ascii_email,
                "reason": "Valid syntax"
            }
            
        except EmailNotValidError as e:
            logger.warning(f"❌ Invalid email syntax: {email} - {str(e)}")
            return {
                "valid": False,
                "email": email,
                "reason": str(e)
            }
        except Exception as e:
            logger.error(f"❌ Error validating email {email}: {str(e)}")
            return {
                "valid": False,
                "email": email,
                "reason": f"Validation error: {str(e)}"
            }
    
    def _is_spam_email(self, email: str) -> bool:
        """Check if email matches spam patterns"""
        email_lower = email.lower()
        for pattern in self.spam_patterns:
            if re.search(pattern, email_lower):
                logger.debug(f"Spam email detected: {email} (pattern: {pattern})")
                return True
        return False
    
    def extract_emails_from_text(self, text: str) -> list[str]:
        """
        Extract all valid email addresses from text
        
        Args:
            text: Text to search for emails
            
        Returns:
            List of valid email addresses
        """
        if not text:
            return []
        
        found_emails = []
        
        # Try each pattern
        for pattern in self.common_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            found_emails.extend(matches)
        
        # Validate and deduplicate
        valid_emails = []
        seen = set()
        
        for email in found_emails:
            email = email.strip().lower()
            if email not in seen:
                result = self.validate_email_syntax(email)
                if result["valid"]:
                    valid_emails.append(result["email"])
                    seen.add(email)
        
        logger.info(f"Extracted {len(valid_emails)} valid emails from text")
        return valid_emails
    
    def validate_and_score_email(self, email: str, domain: Optional[str] = None) -> Dict[str, Any]:
        """
        Validate email and provide a quality score
        
        Args:
            email: Email address to validate
            domain: Expected domain (optional)
            
        Returns:
            Dict with validation result and quality score
        """
        result = self.validate_email_syntax(email)
        
        if not result["valid"]:
            result["score"] = 0
            return result
        
        # Calculate quality score (0-100)
        score = 50  # Base score for valid syntax
        
        # Bonus for matching domain
        if domain and result["domain"] == domain:
            score += 20
            result["domain_match"] = True
        else:
            result["domain_match"] = False
        
        # Bonus for common business email patterns
        local_part = result["local_part"]
        if any(keyword in local_part for keyword in ['info', 'contact', 'sales', 'support', 'hello', 'admin']):
            score += 15
            result["business_email"] = True
        else:
            result["business_email"] = False
        
        # Penalty for generic free email providers
        free_providers = ['gmail.com', 'yahoo.com', 'hotmail.com', 'outlook.com']
        if result["domain"] in free_providers:
            score -= 10
            result["free_provider"] = True
        else:
            result["free_provider"] = False
        
        # Bonus for non-free provider
        if not result.get("free_provider"):
            score += 15
        
        result["score"] = min(max(score, 0), 100)
        
        return result


# Singleton instance
_email_validator_service = None


def get_email_validator_service() -> EmailValidatorService:
    """Get or create email validator service instance"""
    global _email_validator_service
    if _email_validator_service is None:
        _email_validator_service = EmailValidatorService()
    return _email_validator_service

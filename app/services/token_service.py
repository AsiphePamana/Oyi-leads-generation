"""
Token Service
Secure token generation and validation for email-based approve/decline actions
Uses HMAC signatures to prevent tampering
"""

import secrets
import hmac
import hashlib
import time
from datetime import datetime, timedelta, timezone
from typing import Tuple
from app.core.config import settings


class TokenService:
    """Service for generating and validating secure tokens"""
    
    # Token expiry in hours (72 hours = 3 days)
    TOKEN_EXPIRY_HOURS = 72
    
    @staticmethod
    def generate_approval_token(request_id: int) -> Tuple[str, datetime]:
        """
        Generate a secure token for approve/decline actions
        
        Token format: {request_id}.{timestamp}.{random}.{signature}
        
        Args:
            request_id: ID of the package request
            
        Returns:
            Tuple of (token_string, expiry_datetime)
        """
        # Generate random component (32 bytes = 256 bits)
        random_part = secrets.token_urlsafe(32)
        
        # Current timestamp
        timestamp = int(time.time())
        
        # Create message to sign
        message = f"{request_id}.{timestamp}.{random_part}"
        
        # Generate HMAC signature
        signature = hmac.new(
            settings.SECRET_KEY.encode(),
            message.encode(),
            hashlib.sha256
        ).hexdigest()[:16]  # Use first 16 chars of signature
        
        # Construct final token
        token = f"{request_id}.{timestamp}.{random_part}.{signature}"
        
        # Calculate expiry time
        expiry = datetime.now(timezone.utc) + timedelta(hours=TokenService.TOKEN_EXPIRY_HOURS)
        
        return token, expiry
    
    @staticmethod
    def validate_token(token: str, request_id: int) -> Tuple[bool, str]:
        """
        Validate a token for approve/decline actions
        
        Checks:
        1. Token format is correct
        2. Request ID matches
        3. Token hasn't expired
        4. Signature is valid (prevents tampering)
        
        Args:
            token: Token string to validate
            request_id: Expected request ID
            
        Returns:
            Tuple of (is_valid, error_message)
            - (True, "Valid") if token is valid
            - (False, "reason") if token is invalid
        """
        try:
            # Split token into parts
            parts = token.split('.')
            
            if len(parts) != 4:
                return False, "Invalid token format"
            
            token_request_id, timestamp, random_part, signature = parts
            
            # Verify request ID matches
            try:
                if int(token_request_id) != request_id:
                    return False, "Token doesn't match request ID"
            except ValueError:
                return False, "Invalid request ID in token"
            
            # Check token expiry
            try:
                token_timestamp = int(timestamp)
                current_timestamp = int(time.time())
                age_seconds = current_timestamp - token_timestamp
                max_age_seconds = TokenService.TOKEN_EXPIRY_HOURS * 3600
                
                if age_seconds > max_age_seconds:
                    hours_old = age_seconds / 3600
                    return False, f"Token expired ({hours_old:.1f} hours old, max {TokenService.TOKEN_EXPIRY_HOURS} hours)"
                
                if age_seconds < 0:
                    return False, "Token timestamp is in the future"
                
            except ValueError:
                return False, "Invalid timestamp in token"
            
            # Verify HMAC signature
            message = f"{token_request_id}.{timestamp}.{random_part}"
            expected_signature = hmac.new(
                settings.SECRET_KEY.encode(),
                message.encode(),
                hashlib.sha256
            ).hexdigest()[:16]
            
            # Use constant-time comparison to prevent timing attacks
            if not hmac.compare_digest(signature, expected_signature):
                return False, "Invalid token signature (token may have been tampered with)"
            
            # All checks passed
            return True, "Valid"
            
        except Exception as e:
            return False, f"Token validation error: {str(e)}"
    
    @staticmethod
    def get_token_age(token: str) -> Tuple[bool, float]:
        """
        Get the age of a token in hours
        
        Args:
            token: Token string
            
        Returns:
            Tuple of (success, age_in_hours)
        """
        try:
            parts = token.split('.')
            if len(parts) != 4:
                return False, 0.0
            
            timestamp = int(parts[1])
            current_timestamp = int(time.time())
            age_seconds = current_timestamp - timestamp
            age_hours = age_seconds / 3600
            
            return True, age_hours
            
        except Exception:
            return False, 0.0
    
    @staticmethod
    def is_token_expired(token: str) -> bool:
        """
        Check if a token is expired
        
        Args:
            token: Token string
            
        Returns:
            True if expired, False otherwise
        """
        success, age_hours = TokenService.get_token_age(token)
        if not success:
            return True
        
        return age_hours > TokenService.TOKEN_EXPIRY_HOURS

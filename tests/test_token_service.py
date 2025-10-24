"""
Tests for Token Service
"""

import time
import pytest
from app.services.token_service import TokenService


class TestTokenService:
    """Test suite for TokenService"""
    
    def test_generate_token(self):
        """Test token generation"""
        request_id = 123
        token, expiry = TokenService.generate_approval_token(request_id)
        
        # Check token format
        assert isinstance(token, str)
        assert len(token) > 50  # Should be reasonably long
        
        # Check it has 4 parts separated by dots
        parts = token.split('.')
        assert len(parts) == 4
        
        # First part should be request_id
        assert parts[0] == str(request_id)
        
        # Second part should be timestamp
        assert parts[1].isdigit()
        
        # Check expiry is in the future
        from datetime import datetime, timezone
        assert expiry > datetime.now(timezone.utc)
    
    def test_validate_valid_token(self):
        """Test validation of a valid token"""
        request_id = 456
        token, _ = TokenService.generate_approval_token(request_id)
        
        # Should be valid immediately after generation
        is_valid, message = TokenService.validate_token(token, request_id)
        assert is_valid is True
        assert message == "Valid"
    
    def test_validate_wrong_request_id(self):
        """Test validation fails with wrong request ID"""
        request_id = 789
        token, _ = TokenService.generate_approval_token(request_id)
        
        # Try to validate with different request_id
        is_valid, message = TokenService.validate_token(token, 999)
        assert is_valid is False
        assert "doesn't match" in message.lower()
    
    def test_validate_tampered_token(self):
        """Test validation fails with tampered token"""
        request_id = 111
        token, _ = TokenService.generate_approval_token(request_id)
        
        # Tamper with the token (change one character in signature)
        tampered_token = token[:-1] + 'X'
        
        is_valid, message = TokenService.validate_token(tampered_token, request_id)
        assert is_valid is False
        assert "signature" in message.lower() or "tampered" in message.lower()
    
    def test_validate_invalid_format(self):
        """Test validation fails with invalid format"""
        request_id = 222
        
        # Invalid formats
        invalid_tokens = [
            "invalid",
            "too.few.parts",
            "123",
            "",
        ]
        
        for invalid_token in invalid_tokens:
            is_valid, message = TokenService.validate_token(invalid_token, request_id)
            assert is_valid is False
    
    def test_token_age(self):
        """Test token age calculation"""
        request_id = 333
        token, _ = TokenService.generate_approval_token(request_id)
        
        # Should be very new (less than 1 second old)
        success, age_hours = TokenService.get_token_age(token)
        assert success is True
        assert age_hours < 0.001  # Less than 1 second = 0.000277 hours
    
    def test_token_not_expired_immediately(self):
        """Test token is not expired immediately after generation"""
        request_id = 444
        token, _ = TokenService.generate_approval_token(request_id)
        
        # Should not be expired
        is_expired = TokenService.is_token_expired(token)
        assert is_expired is False
    
    def test_unique_tokens(self):
        """Test that generated tokens are unique"""
        request_id = 555
        
        # Generate multiple tokens
        tokens = []
        for _ in range(10):
            token, _ = TokenService.generate_approval_token(request_id)
            tokens.append(token)
            time.sleep(0.001)  # Small delay to ensure different timestamps
        
        # All tokens should be unique
        assert len(set(tokens)) == len(tokens)
    
    def test_token_parts_format(self):
        """Test that token parts are correctly formatted"""
        request_id = 666
        token, _ = TokenService.generate_approval_token(request_id)
        
        parts = token.split('.')
        request_id_part, timestamp_part, random_part, signature_part = parts
        
        # Check request_id part
        assert request_id_part == str(request_id)
        
        # Check timestamp part (should be numeric and reasonable)
        timestamp = int(timestamp_part)
        current_time = int(time.time())
        assert abs(timestamp - current_time) < 5  # Within 5 seconds
        
        # Check random part (should be base64-like)
        assert len(random_part) > 20
        
        # Check signature part (should be hex string, 16 chars)
        assert len(signature_part) == 16
        assert all(c in '0123456789abcdef' for c in signature_part)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

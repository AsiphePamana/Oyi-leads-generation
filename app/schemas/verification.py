from pydantic import BaseModel, EmailStr, validator
from typing import Optional
from datetime import datetime
from app.models.verification import VerificationType
from urllib.parse import unquote

class EmailVerificationRequest(BaseModel):
    email: EmailStr

class EmailVerificationConfirm(BaseModel):
    token: str
    
    @validator('token')
    def normalize_token(cls, v):
        """Normalize token: URL decode, strip whitespace, ensure consistency"""
        if not v:
            raise ValueError('Token cannot be empty')
        # URL decode in case token is URL encoded
        decoded = unquote(v)
        # Strip whitespace
        normalized = decoded.strip()
        # Ensure it's not empty after normalization
        if not normalized:
            raise ValueError('Token cannot be empty after normalization')
        return normalized

class PasswordResetRequest(BaseModel):
    email: EmailStr

class PasswordResetConfirm(BaseModel):
    token: str
    new_password: str
    
    @validator('token')
    def normalize_token(cls, v):
        """Normalize token: URL decode, strip whitespace, ensure consistency"""
        if not v:
            raise ValueError('Token cannot be empty')
        # URL decode in case token is URL encoded
        decoded = unquote(v)
        # Strip whitespace
        normalized = decoded.strip()
        # Ensure it's not empty after normalization
        if not normalized:
            raise ValueError('Token cannot be empty after normalization')
        return normalized

class VerificationTokenResponse(BaseModel):
    message: str
    expires_at: Optional[datetime] = None

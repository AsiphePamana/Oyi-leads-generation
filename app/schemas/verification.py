from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime
from app.models.verification import VerificationType

class EmailVerificationRequest(BaseModel):
    email: EmailStr

class EmailVerificationConfirm(BaseModel):
    token: str

class PasswordResetRequest(BaseModel):
    email: EmailStr

class PasswordResetConfirm(BaseModel):
    token: str
    new_password: str

class VerificationTokenResponse(BaseModel):
    message: str
    expires_at: Optional[datetime] = None

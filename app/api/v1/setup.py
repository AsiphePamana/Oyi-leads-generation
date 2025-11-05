"""
One-time setup endpoint for creating super admin
This endpoint should be disabled after initial setup
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.user import User, UserRole
from app.core.security import get_password_hash
from pydantic import BaseModel, EmailStr
import os

router = APIRouter()

class SuperAdminCreate(BaseModel):
    email: EmailStr
    password: str
    first_name: str
    last_name: str
    company_name: str = "SICS Digital Agency"
    secret_key: str  # Required to prevent unauthorized access

# Set this in environment variables for security
SETUP_SECRET_KEY = os.getenv("SETUP_SECRET_KEY", "oyi-setup-secret-2025")

@router.post("/create-super-admin")
async def create_super_admin(
    data: SuperAdminCreate,
    db: Session = Depends(get_db)
):
    """
    Create super admin account
    Requires secret key for security
    """
    
    # Verify secret key
    if data.secret_key != SETUP_SECRET_KEY:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid setup secret key"
        )
    
    try:
        # Check if user already exists
        existing_user = db.query(User).filter(User.email == data.email).first()
        
        if existing_user:
            # Update existing user to super admin
            existing_user.role = UserRole.SUPER_ADMIN
            existing_user.password_hash = get_password_hash(data.password)
            existing_user.first_name = data.first_name
            existing_user.last_name = data.last_name
            existing_user.company_name = data.company_name
            existing_user.is_active = True
            existing_user.is_email_verified = True
            
            db.commit()
            db.refresh(existing_user)
            
            return {
                "success": True,
                "message": "Super admin updated successfully",
                "user_id": existing_user.id,
                "email": existing_user.email,
                "role": existing_user.role
            }
        else:
            # Create new super admin
            new_user = User(
                email=data.email,
                password_hash=get_password_hash(data.password),
                first_name=data.first_name,
                last_name=data.last_name,
                company_name=data.company_name,
                role=UserRole.SUPER_ADMIN,
                is_active=True,
                is_email_verified=True
            )
            
            db.add(new_user)
            db.commit()
            db.refresh(new_user)
            
            return {
                "success": True,
                "message": "Super admin created successfully",
                "user_id": new_user.id,
                "email": new_user.email,
                "role": new_user.role
            }
            
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating super admin: {str(e)}"
        )

@router.get("/health-check")
async def health_check():
    """Simple health check endpoint"""
    return {"status": "ok", "message": "Setup endpoint is available"}

#!/usr/bin/env python3
"""Direct test of invitation creation"""

import sys
sys.path.insert(0, '/home/asiphepamana/Documents/Development/Oyi Lead Generation/Oyi-backend/Oyi-leads-generation')

from app.core.database import SessionLocal
from app.models.invitation import Invitation, InvitationType, InvitationStatus
from app.models.user import User
from datetime import datetime, timezone, timedelta
import secrets

def test_invitation():
    db = SessionLocal()
    try:
        # Get a super admin user
        super_admin = db.query(User).filter(User.email == "asiphe.pamana@sics.co.za").first()
        
        if not super_admin:
            print("❌ Super admin not found")
            return
        
        print(f"✅ Found super admin: {super_admin.email}")
        
        # Generate invitation
        token = secrets.token_urlsafe(32)
        expires_at = datetime.now(timezone.utc) + timedelta(days=7)
        
        print(f"✅ Generated token: {token[:20]}...")
        
        # Create invitation - use .value to get the string value
        invitation = Invitation(
            email="test-direct@example.com",
            token=token,
            invitation_type=InvitationType.SUPER_ADMIN.value,  # Use .value
            invited_by_id=super_admin.id,
            expires_at=expires_at,
            status=InvitationStatus.PENDING.value,  # Use .value
            organization_id=None,
            team_id=None,
            organization_role=None,
            team_role=None,
            message="Test invitation"
        )
        
        print("✅ Created invitation object")
        
        # Set extra_data
        invitation.extra_data = {
            "first_name": "Test",
            "last_name": "User",
            "invited_by_email": super_admin.email
        }
        
        print("✅ Set extra_data")
        
        # Add to database
        db.add(invitation)
        print("✅ Added to session")
        
        # Commit
        db.commit()
        print("✅ Committed to database")
        
        db.refresh(invitation)
        print(f"✅ SUCCESS! Invitation ID: {invitation.id}")
        print(f"   Email: {invitation.email}")
        print(f"   Token: {invitation.token[:20]}...")
        print(f"   Extra data: {invitation.extra_data}")
        
    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    test_invitation()

#!/usr/bin/env python3
"""
Test Registration Flow
This script simulates the registration process to identify issues
"""

import sys
from datetime import datetime, timezone, timedelta
from app.core.database import get_db
from app.models.user import User, UserRole
from app.models.verification import VerificationToken, VerificationType
from app.models.organization import Organization
from app.models.associations import UserOrganization, OrganizationRole
from app.core.security import get_password_hash
from app.core.email import email_service
from app.core.config import settings

def test_registration_flow(email: str):
    """Test the complete registration flow"""
    
    print("\n" + "🧪" * 35)
    print("  TESTING REGISTRATION FLOW")
    print("🧪" * 35 + "\n")
    
    db = next(get_db())
    
    try:
        # Step 1: Check if user exists
        print("=" * 70)
        print("STEP 1: Check if user exists")
        print("=" * 70)
        
        existing_user = db.query(User).filter(User.email == email).first()
        if existing_user:
            print(f"❌ User already exists: {email}")
            print(f"   User ID: {existing_user.id}")
            print(f"   Verified: {existing_user.is_email_verified}")
            return False
        
        print(f"✅ Email available: {email}")
        
        # Step 2: Create user
        print("\n" + "=" * 70)
        print("STEP 2: Create user")
        print("=" * 70)
        
        hashed_password = get_password_hash("TestPassword123!")
        new_user = User(
            email=email,
            password_hash=hashed_password,
            first_name="Test",
            last_name="User",
            company_name="Test Company",
            role=UserRole.MEMBER
        )
        
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        
        print(f"✅ User created:")
        print(f"   User ID: {new_user.id}")
        print(f"   Email: {new_user.email}")
        print(f"   Verified: {new_user.is_email_verified}")
        
        # Step 3: Create organization
        print("\n" + "=" * 70)
        print("STEP 3: Create organization")
        print("=" * 70)
        
        new_org = Organization(
            name=f"{new_user.first_name}'s Organization",
            created_by_user_id=new_user.id
        )
        db.add(new_org)
        db.commit()
        db.refresh(new_org)
        
        print(f"✅ Organization created:")
        print(f"   Org ID: {new_org.id}")
        print(f"   Name: {new_org.name}")
        
        # Step 4: Link user to organization
        print("\n" + "=" * 70)
        print("STEP 4: Link user to organization")
        print("=" * 70)
        
        user_org = UserOrganization(
            user_id=new_user.id,
            organization_id=new_org.id,
            role=OrganizationRole.OWNER
        )
        db.add(user_org)
        db.commit()
        
        print(f"✅ User linked to organization")
        
        # Step 5: Create verification token
        print("\n" + "=" * 70)
        print("STEP 5: Create verification token")
        print("=" * 70)
        
        generated_token = VerificationToken.generate_token()
        print(f"📝 Generated token: {generated_token}")
        print(f"📝 Token length: {len(generated_token)}")
        
        verification_token = VerificationToken(
            token=generated_token,
            user_id=new_user.id,
            token_type=VerificationType.EMAIL_VERIFICATION,
            expires_at=datetime.now(timezone.utc) + timedelta(hours=24)
        )
        db.add(verification_token)
        db.commit()
        db.refresh(verification_token)
        
        print(f"✅ Token saved to database:")
        print(f"   Token ID: {verification_token.id}")
        print(f"   User ID: {verification_token.user_id}")
        print(f"   Token: {verification_token.token}")
        print(f"   Expires at: {verification_token.expires_at}")
        print(f"   Is used: {verification_token.is_used}")
        
        # Step 6: Generate verification URL
        print("\n" + "=" * 70)
        print("STEP 6: Generate verification URL")
        print("=" * 70)
        
        verification_url = f"{settings.FRONTEND_URL}/verify-email?token={verification_token.token}"
        print(f"📧 Verification URL:")
        print(f"   {verification_url}")
        print(f"   FRONTEND_URL: {settings.FRONTEND_URL}")
        
        # Step 7: Test email sending
        print("\n" + "=" * 70)
        print("STEP 7: Send verification email")
        print("=" * 70)
        
        print(f"📧 Attempting to send email to: {email}")
        print(f"   SMTP Host: {settings.SYSTEM_SMTP_HOST}")
        print(f"   SMTP Port: {settings.SYSTEM_SMTP_PORT}")
        print(f"   SMTP User: {settings.SYSTEM_SMTP_USERNAME}")
        print(f"   SMTP TLS: {settings.SYSTEM_SMTP_USE_TLS}")
        
        user_name = f"{new_user.first_name} {new_user.last_name}".strip()
        
        try:
            email_sent = email_service.send_verification_email(
                email=new_user.email,
                token=verification_token.token,
                user_name=user_name
            )
            
            if email_sent:
                print(f"✅ Email sent successfully!")
            else:
                print(f"❌ Email sending failed (returned False)")
                print(f"   Check SMTP credentials and configuration")
        except Exception as email_error:
            print(f"❌ Email sending threw exception: {email_error}")
            import traceback
            traceback.print_exc()
        
        # Step 8: Verify everything is in database
        print("\n" + "=" * 70)
        print("STEP 8: Verify database state")
        print("=" * 70)
        
        # Check user
        user_check = db.query(User).filter(User.id == new_user.id).first()
        print(f"✅ User in database: {user_check is not None}")
        if user_check:
            print(f"   Email: {user_check.email}")
            print(f"   Verified: {user_check.is_email_verified}")
        
        # Check token
        token_check = db.query(VerificationToken).filter(
            VerificationToken.id == verification_token.id
        ).first()
        print(f"✅ Token in database: {token_check is not None}")
        if token_check:
            print(f"   Token: {token_check.token[:8]}...{token_check.token[-8:]}")
            print(f"   User ID: {token_check.user_id}")
            print(f"   Used: {token_check.is_used}")
        
        # Check organization
        org_check = db.query(Organization).filter(Organization.id == new_org.id).first()
        print(f"✅ Organization in database: {org_check is not None}")
        
        # Check user-org link
        user_org_check = db.query(UserOrganization).filter(
            UserOrganization.user_id == new_user.id,
            UserOrganization.organization_id == new_org.id
        ).first()
        print(f"✅ User-Org link in database: {user_org_check is not None}")
        
        print("\n" + "=" * 70)
        print("✅ REGISTRATION FLOW TEST COMPLETE")
        print("=" * 70)
        print(f"\nTest user created: {email}")
        print(f"User ID: {new_user.id}")
        print(f"Verification token: {verification_token.token}")
        print(f"\nYou can now test verification with:")
        print(f"  {verification_url}")
        print("\n" + "=" * 70)
        
        return True
        
    except Exception as e:
        print(f"\n❌ ERROR during registration flow: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
        return False
    finally:
        db.close()

def cleanup_test_user(email: str):
    """Clean up test user"""
    db = next(get_db())
    
    try:
        user = db.query(User).filter(User.email == email).first()
        if user:
            # Delete tokens
            db.query(VerificationToken).filter(VerificationToken.user_id == user.id).delete()
            
            # Delete user-org links
            db.query(UserOrganization).filter(UserOrganization.user_id == user.id).delete()
            
            # Delete organizations created by user
            db.query(Organization).filter(Organization.created_by_user_id == user.id).delete()
            
            # Delete user
            db.delete(user)
            db.commit()
            
            print(f"✅ Cleaned up test user: {email}")
        else:
            print(f"❌ User not found: {email}")
    except Exception as e:
        print(f"❌ Error cleaning up: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage:")
        print("  Test registration: python test_registration_flow.py test@example.com")
        print("  Cleanup test user: python test_registration_flow.py cleanup test@example.com")
        sys.exit(1)
    
    if sys.argv[1] == "cleanup" and len(sys.argv) > 2:
        cleanup_test_user(sys.argv[2])
    else:
        email = sys.argv[1]
        test_registration_flow(email)

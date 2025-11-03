#!/usr/bin/env python3
"""
Test Token Verification
Simulates what happens when user clicks verification link
"""

import sys
from datetime import datetime, timezone
from app.core.database import get_db
from app.models.verification import VerificationToken, VerificationType
from app.models.user import User

def verify_token(token_string):
    """Simulate the verification endpoint"""
    
    print("\n" + "=" * 70)
    print("🔍 SIMULATING EMAIL VERIFICATION")
    print("=" * 70)
    print(f"Token: {token_string}")
    print()
    
    db = next(get_db())
    
    try:
        # Step 1: Find token
        print("Step 1: Searching for token in database...")
        token = db.query(VerificationToken).filter(
            VerificationToken.token == token_string,
            VerificationToken.token_type == VerificationType.EMAIL_VERIFICATION,
            VerificationToken.is_used == False
        ).first()
        
        if not token:
            print("❌ Token NOT found or already used!")
            
            # Check if it exists but is used
            used_token = db.query(VerificationToken).filter(
                VerificationToken.token == token_string
            ).first()
            
            if used_token:
                print(f"   Token exists but is_used={used_token.is_used}")
                print(f"   Used at: {used_token.used_at}")
            else:
                print("   Token doesn't exist in database at all")
            
            return False
        
        print("✅ Token found!")
        print(f"   Token ID: {token.id}")
        print(f"   User ID: {token.user_id}")
        print(f"   Created: {token.created_at}")
        print(f"   Expires: {token.expires_at}")
        print()
        
        # Step 2: Check if expired
        print("Step 2: Checking if token is expired...")
        if token.is_expired():
            print(f"❌ Token expired at {token.expires_at}")
            print(f"   Current time: {datetime.now(timezone.utc)}")
            return False
        
        print("✅ Token is still valid")
        print()
        
        # Step 3: Get user
        print("Step 3: Getting user...")
        user = token.user
        print(f"✅ User found: {user.email}")
        print(f"   User ID: {user.id}")
        print(f"   Current verification status: {user.is_email_verified}")
        print()
        
        # Step 4: Verify user
        print("Step 4: Marking user as verified...")
        user.is_email_verified = True
        
        # Step 5: Mark token as used
        print("Step 5: Marking token as used...")
        token.is_used = True
        token.used_at = datetime.now(timezone.utc)
        
        # Step 6: Commit
        print("Step 6: Committing to database...")
        db.commit()
        
        # Step 7: Verify changes
        print("Step 7: Verifying changes...")
        db.refresh(user)
        db.refresh(token)
        
        print(f"✅ User verification status: {user.is_email_verified}")
        print(f"✅ Token is_used: {token.is_used}")
        print(f"✅ Token used_at: {token.used_at}")
        print()
        
        print("=" * 70)
        print("🎉 EMAIL VERIFICATION SUCCESSFUL!")
        print("=" * 70)
        print(f"User {user.email} is now verified and can log in!")
        print()
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error during verification: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
        return False
    finally:
        db.close()

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python test_verify_token.py <token>")
        sys.exit(1)
    
    token = sys.argv[1]
    success = verify_token(token)
    sys.exit(0 if success else 1)

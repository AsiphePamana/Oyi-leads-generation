#!/usr/bin/env python3
"""
Resend Verification Emails Script
This script helps resend verification emails to users who haven't verified yet
"""

import sys
from datetime import datetime, timezone, timedelta
from app.core.database import get_db
from app.models.verification import VerificationToken, VerificationType
from app.models.user import User
from app.core.email import email_service
from app.core.config import settings

def resend_verification_email(email: str):
    """Resend verification email to a specific user"""
    
    db = next(get_db())
    
    try:
        # Find user
        user = db.query(User).filter(User.email == email).first()
        
        if not user:
            print(f"❌ User not found: {email}")
            return False
        
        if user.is_email_verified:
            print(f"✅ User {email} is already verified!")
            return True
        
        print(f"📧 Resending verification email to: {email}")
        print(f"   User ID: {user.id}")
        
        # Invalidate old tokens
        old_tokens = db.query(VerificationToken).filter(
            VerificationToken.user_id == user.id,
            VerificationToken.token_type == VerificationType.EMAIL_VERIFICATION,
            VerificationToken.is_used == False
        ).all()
        
        if old_tokens:
            print(f"   Invalidating {len(old_tokens)} old token(s)...")
            for token in old_tokens:
                token.is_used = True
                token.used_at = datetime.now(timezone.utc)
        
        # Create new verification token
        new_token = VerificationToken(
            token=VerificationToken.generate_token(),
            user_id=user.id,
            token_type=VerificationType.EMAIL_VERIFICATION,
            expires_at=datetime.now(timezone.utc) + timedelta(hours=24)
        )
        db.add(new_token)
        db.commit()
        db.refresh(new_token)
        
        print(f"   ✅ New token created: {new_token.token[:8]}...{new_token.token[-8:]}")
        print(f"   Expires at: {new_token.expires_at}")
        
        # Generate verification URL
        verification_url = f"{settings.FRONTEND_URL}/verify-email?token={new_token.token}"
        print(f"   🔗 Verification URL: {verification_url}")
        
        # Send email
        user_name = f"{user.first_name} {user.last_name}".strip() or None
        email_sent = email_service.send_verification_email(
            email=user.email,
            token=new_token.token,
            user_name=user_name
        )
        
        if email_sent:
            print(f"   ✅ Email sent successfully!")
            return True
        else:
            print(f"   ❌ Failed to send email")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
        return False
    finally:
        db.close()

def resend_to_all_unverified():
    """Resend verification emails to all unverified users"""
    
    db = next(get_db())
    
    try:
        # Get all unverified users
        unverified_users = db.query(User).filter(
            User.is_email_verified == False
        ).all()
        
        if not unverified_users:
            print("✅ No unverified users found!")
            return
        
        print(f"Found {len(unverified_users)} unverified users")
        print("=" * 70)
        
        success_count = 0
        fail_count = 0
        
        for user in unverified_users:
            print(f"\n📧 Processing: {user.email}")
            
            # Ask for confirmation for each user
            response = input(f"   Resend verification email? (y/n/q): ").lower()
            
            if response == 'q':
                print("   Quitting...")
                break
            elif response == 'y':
                if resend_verification_email(user.email):
                    success_count += 1
                else:
                    fail_count += 1
            else:
                print("   Skipped")
        
        print("\n" + "=" * 70)
        print(f"✅ Successfully sent: {success_count}")
        print(f"❌ Failed: {fail_count}")
        print(f"⏭️  Skipped: {len(unverified_users) - success_count - fail_count}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

def list_unverified_users():
    """List all unverified users"""
    
    db = next(get_db())
    
    try:
        unverified_users = db.query(User).filter(
            User.is_email_verified == False
        ).all()
        
        if not unverified_users:
            print("✅ No unverified users found!")
            return
        
        print(f"\n📋 Unverified Users ({len(unverified_users)}):")
        print("=" * 70)
        
        for idx, user in enumerate(unverified_users, 1):
            print(f"\n{idx}. {user.email}")
            print(f"   User ID: {user.id}")
            print(f"   Name: {user.first_name} {user.last_name}")
            print(f"   Created: {user.created_at}")
            
            # Check for existing tokens
            tokens = db.query(VerificationToken).filter(
                VerificationToken.user_id == user.id,
                VerificationToken.token_type == VerificationType.EMAIL_VERIFICATION
            ).order_by(VerificationToken.created_at.desc()).all()
            
            if tokens:
                latest_token = tokens[0]
                print(f"   Latest token: {latest_token.token[:8]}...")
                print(f"   Token created: {latest_token.created_at}")
                print(f"   Token expires: {latest_token.expires_at}")
                print(f"   Token used: {latest_token.is_used}")
                
                if latest_token.is_expired():
                    print(f"   Status: ⚠️  EXPIRED")
                elif latest_token.is_used:
                    print(f"   Status: ✅ USED (but user not verified?)")
                else:
                    print(f"   Status: ✅ VALID")
            else:
                print(f"   Status: ❌ No tokens found")
        
        print("\n" + "=" * 70)
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

def main():
    """Main function"""
    
    print("\n" + "📧" * 35)
    print("  RESEND VERIFICATION EMAILS")
    print("📧" * 35 + "\n")
    
    if len(sys.argv) > 1:
        # Resend to specific email
        email = sys.argv[1]
        resend_verification_email(email)
    else:
        # Interactive menu
        print("Options:")
        print("1. List unverified users")
        print("2. Resend to specific user")
        print("3. Resend to all unverified users")
        print("4. Exit")
        print()
        
        choice = input("Select option (1-4): ").strip()
        
        if choice == "1":
            list_unverified_users()
        elif choice == "2":
            email = input("Enter email address: ").strip()
            if email:
                resend_verification_email(email)
            else:
                print("❌ No email provided")
        elif choice == "3":
            print("\n⚠️  WARNING: This will resend emails to ALL unverified users!")
            confirm = input("Are you sure? (yes/no): ").lower()
            if confirm == "yes":
                resend_to_all_unverified()
            else:
                print("Cancelled")
        elif choice == "4":
            print("Goodbye!")
        else:
            print("❌ Invalid option")

if __name__ == "__main__":
    main()

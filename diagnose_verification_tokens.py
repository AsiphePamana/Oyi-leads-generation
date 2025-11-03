#!/usr/bin/env python3
"""
Comprehensive Verification Token Diagnostic Script
This script checks token creation, retrieval, and the entire verification flow
"""

import sys
from datetime import datetime, timezone, timedelta
from sqlalchemy import func
from app.core.database import get_db
from app.models.verification import VerificationToken, VerificationType
from app.models.user import User
from app.core.config import settings

def print_section(title):
    """Print a formatted section header"""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)

def diagnose_verification_system():
    """Run comprehensive diagnostics on the verification system"""
    
    print("\n" + "🔍" * 35)
    print("  VERIFICATION TOKEN DIAGNOSTIC TOOL")
    print("🔍" * 35)
    
    db = next(get_db())
    
    try:
        # 1. Check FRONTEND_URL Configuration
        print_section("1️⃣  FRONTEND_URL CONFIGURATION")
        print(f"Current FRONTEND_URL: {settings.FRONTEND_URL}")
        
        if "localhost" in settings.FRONTEND_URL or "127.0.0.1" in settings.FRONTEND_URL:
            print("⚠️  WARNING: FRONTEND_URL points to localhost")
            print("   This will only work on your local machine!")
        elif "192.168." in settings.FRONTEND_URL or "10." in settings.FRONTEND_URL:
            print("⚠️  WARNING: FRONTEND_URL points to local network IP")
            print("   This will only work on your local network!")
        elif "onrender.com" in settings.FRONTEND_URL:
            print("✅ GOOD: FRONTEND_URL points to production (Render)")
        else:
            print("❓ UNKNOWN: Verify this is the correct URL")
        
        # 2. Database Connection Check
        print_section("2️⃣  DATABASE CONNECTION")
        try:
            db.execute("SELECT 1")
            print("✅ Database connection successful")
        except Exception as e:
            print(f"❌ Database connection failed: {e}")
            return
        
        # 3. Token Statistics
        print_section("3️⃣  TOKEN STATISTICS")
        
        total_tokens = db.query(VerificationToken).count()
        print(f"Total tokens (all types): {total_tokens}")
        
        email_verification_tokens = db.query(VerificationToken).filter(
            VerificationToken.token_type == VerificationType.EMAIL_VERIFICATION
        ).count()
        print(f"Email verification tokens: {email_verification_tokens}")
        
        password_reset_tokens = db.query(VerificationToken).filter(
            VerificationToken.token_type == VerificationType.PASSWORD_RESET
        ).count()
        print(f"Password reset tokens: {password_reset_tokens}")
        
        # 4. Token Status Breakdown
        print_section("4️⃣  EMAIL VERIFICATION TOKEN STATUS")
        
        unused_tokens = db.query(VerificationToken).filter(
            VerificationToken.token_type == VerificationType.EMAIL_VERIFICATION,
            VerificationToken.is_used == False
        ).count()
        print(f"Unused tokens: {unused_tokens}")
        
        used_tokens = db.query(VerificationToken).filter(
            VerificationToken.token_type == VerificationType.EMAIL_VERIFICATION,
            VerificationToken.is_used == True
        ).count()
        print(f"Used tokens: {used_tokens}")
        
        # Check expired tokens
        now = datetime.now(timezone.utc)
        expired_unused = db.query(VerificationToken).filter(
            VerificationToken.token_type == VerificationType.EMAIL_VERIFICATION,
            VerificationToken.is_used == False,
            VerificationToken.expires_at < now
        ).count()
        print(f"Expired (unused) tokens: {expired_unused}")
        
        valid_tokens = db.query(VerificationToken).filter(
            VerificationToken.token_type == VerificationType.EMAIL_VERIFICATION,
            VerificationToken.is_used == False,
            VerificationToken.expires_at > now
        ).count()
        print(f"Valid (unused, not expired) tokens: {valid_tokens}")
        
        # 5. Recent Tokens
        print_section("5️⃣  RECENT EMAIL VERIFICATION TOKENS (Last 10)")
        
        recent_tokens = db.query(VerificationToken).filter(
            VerificationToken.token_type == VerificationType.EMAIL_VERIFICATION
        ).order_by(VerificationToken.created_at.desc()).limit(10).all()
        
        if not recent_tokens:
            print("❌ No verification tokens found in database!")
            print("   This means no users have registered, or tokens were deleted.")
        else:
            for idx, token in enumerate(recent_tokens, 1):
                user = db.query(User).filter(User.id == token.user_id).first()
                user_email = user.email if user else "Unknown"
                user_verified = user.is_email_verified if user else False
                
                print(f"\n{idx}. Token ID: {token.id}")
                print(f"   User: {user_email} (ID: {token.user_id})")
                print(f"   User Verified: {user_verified}")
                print(f"   Token: {token.token[:8]}...{token.token[-8:]}")
                print(f"   Created: {token.created_at}")
                print(f"   Expires: {token.expires_at}")
                print(f"   Used: {token.is_used}")
                if token.is_used:
                    print(f"   Used At: {token.used_at}")
                
                # Check if expired
                if token.expires_at < now:
                    print(f"   ⚠️  EXPIRED")
                elif token.is_used:
                    print(f"   ✅ USED")
                else:
                    print(f"   ✅ VALID")
        
        # 6. Users Awaiting Verification
        print_section("6️⃣  USERS AWAITING EMAIL VERIFICATION")
        
        unverified_users = db.query(User).filter(
            User.is_email_verified == False
        ).all()
        
        if not unverified_users:
            print("✅ No users awaiting verification")
        else:
            print(f"Found {len(unverified_users)} unverified users:\n")
            for user in unverified_users:
                print(f"• {user.email} (ID: {user.id})")
                print(f"  Created: {user.created_at}")
                
                # Check if they have a valid token
                valid_token = db.query(VerificationToken).filter(
                    VerificationToken.user_id == user.id,
                    VerificationToken.token_type == VerificationType.EMAIL_VERIFICATION,
                    VerificationToken.is_used == False,
                    VerificationToken.expires_at > now
                ).first()
                
                if valid_token:
                    print(f"  ✅ Has valid token: {valid_token.token[:8]}...")
                    verification_url = f"{settings.FRONTEND_URL}/verify-email?token={valid_token.token}"
                    print(f"  🔗 Verification URL: {verification_url}")
                else:
                    print(f"  ❌ No valid token (may be expired or used)")
                print()
        
        # 7. Token Cleanup Task Status
        print_section("7️⃣  TOKEN CLEANUP STATUS")
        
        # Tokens that would be cleaned up (expired > 7 days)
        cleanup_cutoff = now - timedelta(days=7)
        tokens_to_cleanup = db.query(VerificationToken).filter(
            VerificationToken.expires_at < cleanup_cutoff
        ).count()
        print(f"Tokens eligible for cleanup (expired > 7 days): {tokens_to_cleanup}")
        
        # Old used tokens (> 30 days)
        old_used_cutoff = now - timedelta(days=30)
        old_used_tokens = db.query(VerificationToken).filter(
            VerificationToken.is_used == True,
            VerificationToken.used_at < old_used_cutoff
        ).count()
        print(f"Old used tokens (> 30 days): {old_used_tokens}")
        
        # 8. Test Token Generation
        print_section("8️⃣  TOKEN GENERATION TEST")
        
        test_token = VerificationToken.generate_token()
        print(f"Generated test token: {test_token}")
        print(f"Token length: {len(test_token)}")
        print(f"Token format: UUID v4")
        
        # Check if token is unique
        existing = db.query(VerificationToken).filter(
            VerificationToken.token == test_token
        ).first()
        
        if existing:
            print("⚠️  WARNING: Generated token already exists in database!")
            print("   This is extremely unlikely and may indicate an issue.")
        else:
            print("✅ Token is unique")
        
        # 9. Recommendations
        print_section("9️⃣  RECOMMENDATIONS")
        
        issues_found = []
        
        if "localhost" in settings.FRONTEND_URL or "192.168." in settings.FRONTEND_URL:
            issues_found.append("⚠️  Update FRONTEND_URL for production")
        
        if expired_unused > 0:
            issues_found.append(f"⚠️  {expired_unused} expired tokens should be cleaned up")
        
        if len(unverified_users) > 0:
            issues_found.append(f"⚠️  {len(unverified_users)} users awaiting verification")
        
        if not issues_found:
            print("✅ No issues found! System looks healthy.")
        else:
            print("Issues found:")
            for issue in issues_found:
                print(f"  {issue}")
        
        print("\n" + "=" * 70)
        print("✅ DIAGNOSTIC COMPLETE")
        print("=" * 70 + "\n")
        
    except Exception as e:
        print(f"\n❌ Error during diagnostics: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

def test_token_lookup(token_string):
    """Test looking up a specific token"""
    print_section(f"🔎 TESTING TOKEN LOOKUP")
    print(f"Token: {token_string}")
    
    db = next(get_db())
    
    try:
        # Try to find the token
        token = db.query(VerificationToken).filter(
            VerificationToken.token == token_string
        ).first()
        
        if not token:
            print("❌ Token NOT found in database")
            
            # Show similar tokens
            print("\nSearching for similar tokens...")
            similar = db.query(VerificationToken).filter(
                VerificationToken.token.like(f"{token_string[:8]}%")
            ).all()
            
            if similar:
                print(f"Found {len(similar)} tokens starting with {token_string[:8]}:")
                for t in similar:
                    print(f"  • {t.token}")
            else:
                print("No similar tokens found")
        else:
            print("✅ Token FOUND in database!")
            print(f"   Token ID: {token.id}")
            print(f"   User ID: {token.user_id}")
            print(f"   Type: {token.token_type}")
            print(f"   Created: {token.created_at}")
            print(f"   Expires: {token.expires_at}")
            print(f"   Used: {token.is_used}")
            if token.is_used:
                print(f"   Used At: {token.used_at}")
            
            # Check if expired
            if token.is_expired():
                print("   ⚠️  Token is EXPIRED")
            elif token.is_used:
                print("   ⚠️  Token is already USED")
            else:
                print("   ✅ Token is VALID")
    
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    if len(sys.argv) > 1:
        # Test specific token
        test_token_lookup(sys.argv[1])
    else:
        # Run full diagnostics
        diagnose_verification_system()

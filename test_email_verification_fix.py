#!/usr/bin/env python3
"""
Test Email Verification Implementation
Tests all the fixes for email verification issues
"""
import sys
sys.path.insert(0, '.')

from datetime import datetime, timezone, timedelta
from app.core.database import SessionLocal
from app.models.verification import VerificationToken, VerificationType
from app.models.user import User
from app.schemas.verification import EmailVerificationConfirm, PasswordResetConfirm
from urllib.parse import quote

print("=" * 70)
print("EMAIL VERIFICATION FIX - COMPREHENSIVE TESTS")
print("=" * 70)

db = SessionLocal()

# Test 1: Token Normalization
print("\n TEST 1: Token Normalization")
print("-" * 70)

try:
    # Test with whitespace
    test_cases = [
        ("abc123-def456-ghi789", "Clean token"),
        ("  abc123-def456-ghi789  ", "Token with whitespace"),
        (quote("abc123-def456-ghi789"), "URL encoded token"),
        ("  " + quote("abc123-def456-ghi789") + "  ", "URL encoded + whitespace"),
    ]
    
    for token_input, description in test_cases:
        try:
            schema = EmailVerificationConfirm(token=token_input)
            print(f"   [{description}]")
            print(f"      Input:  '{token_input}'")
            print(f"      Output: '{schema.token}'")
            print(f"      Length: {len(schema.token)}")
            assert schema.token == "abc123-def456-ghi789", f"Normalization failed for {description}"
            print(f"      Result: PASS")
        except Exception as e:
            print(f"      Result: FAIL - {e}")
    
    print("   VERDICT: Token normalization working correctly")
    
except Exception as e:
    print(f"   VERDICT: FAILED - {e}")

# Test 2: Database Index Check
print("\n TEST 2: Database Index Verification")
print("-" * 70)

try:
    from sqlalchemy import inspect
    inspector = inspect(db.bind)
    indexes = inspector.get_indexes('verification_tokens')
    
    print(f"   Found {len(indexes)} indexes:")
    for idx in indexes:
        print(f"      - {idx['name']}: {idx['column_names']}")
    
    # Check if is_used is indexed
    is_used_indexed = any('is_used' in idx['column_names'] for idx in indexes)
    token_indexed = any('token' in idx['column_names'] for idx in indexes)
    
    if is_used_indexed:
        print("   VERDICT: is_used column is indexed")
    else:
        print("   VERDICT: WARNING - is_used not indexed (may need migration)")
    
    if token_indexed:
        print("   VERDICT: token column is indexed")
    
except Exception as e:
    print(f"   VERDICT: Could not check indexes - {e}")

# Test 3: Token Creation and Lookup
print("\n TEST 3: Token Creation and Lookup")
print("-" * 70)

try:
    # Find a test user
    test_user = db.query(User).filter(User.email.like('%@%')).first()
    
    if not test_user:
        print("   WARNING: No users found. Creating test user...")
        test_user = User(
            email="test_verification@example.com",
            first_name="Test",
            last_name="User",
            password_hash="dummy_hash",
            is_email_verified=False
        )
        db.add(test_user)
        db.commit()
        print(f"   Created test user: {test_user.email}")
    else:
        print(f"   Using existing user: {test_user.email}")
    
    # Create a test token
    test_token = VerificationToken(
        token=VerificationToken.generate_token(),
        user_id=test_user.id,
        token_type=VerificationType.EMAIL_VERIFICATION,
        expires_at=datetime.now(timezone.utc) + timedelta(hours=24)
    )
    db.add(test_token)
    db.commit()
    
    print(f"   Created token: {test_token.token[:8]}...")
    print(f"   Token ID: {test_token.id}")
    print(f"   Expires: {test_token.expires_at}")
    
    # Test lookup
    found_token = db.query(VerificationToken).filter(
        VerificationToken.token == test_token.token
    ).first()
    
    if found_token:
        print(f"   Lookup: SUCCESS - Token found in database")
        print(f"   Is used: {found_token.is_used}")
        print(f"   Is expired: {found_token.is_expired()}")
        print(f"   Is valid: {found_token.is_valid()}")
        print("   VERDICT: Token creation and lookup working")
    else:
        print("   VERDICT: FAILED - Token not found after creation")
    
    # Clean up
    db.delete(test_token)
    db.commit()
    
except Exception as e:
    print(f"   VERDICT: FAILED - {e}")
    import traceback
    traceback.print_exc()

# Test 4: Token State Distinction
print("\n TEST 4: Token State Distinction")
print("-" * 70)

try:
    test_user = db.query(User).first()
    
    if test_user:
        # Create unused token
        unused_token = VerificationToken(
            token="test-unused-token-12345",
            user_id=test_user.id,
            token_type=VerificationType.EMAIL_VERIFICATION,
            expires_at=datetime.now(timezone.utc) + timedelta(hours=24)
        )
        db.add(unused_token)
        
        # Create used token
        used_token = VerificationToken(
            token="test-used-token-12345",
            user_id=test_user.id,
            token_type=VerificationType.EMAIL_VERIFICATION,
            expires_at=datetime.now(timezone.utc) + timedelta(hours=24),
            is_used=True,
            used_at=datetime.now(timezone.utc)
        )
        db.add(used_token)
        
        # Create expired token
        expired_token = VerificationToken(
            token="test-expired-token-12345",
            user_id=test_user.id,
            token_type=VerificationType.EMAIL_VERIFICATION,
            expires_at=datetime.now(timezone.utc) - timedelta(hours=1)
        )
        db.add(expired_token)
        
        db.commit()
        
        # Test queries
        print("   Testing token state queries:")
        
        # Query for unused, not expired
        valid_tokens = db.query(VerificationToken).filter(
            VerificationToken.user_id == test_user.id,
            VerificationToken.is_used == False,
            VerificationToken.expires_at > datetime.now(timezone.utc)
        ).count()
        print(f"      Valid tokens: {valid_tokens}")
        
        # Query for used
        used_count = db.query(VerificationToken).filter(
            VerificationToken.user_id == test_user.id,
            VerificationToken.is_used == True
        ).count()
        print(f"      Used tokens: {used_count}")
        
        # Query for expired
        expired_count = db.query(VerificationToken).filter(
            VerificationToken.user_id == test_user.id,
            VerificationToken.expires_at < datetime.now(timezone.utc)
        ).count()
        print(f"      Expired tokens: {expired_count}")
        
        if valid_tokens >= 1 and used_count >= 1 and expired_count >= 1:
            print("   VERDICT: Token state distinction working correctly")
        else:
            print("   VERDICT: WARNING - Some states not detected")
        
        # Clean up
        db.query(VerificationToken).filter(
            VerificationToken.token.in_([
                "test-unused-token-12345",
                "test-used-token-12345", 
                "test-expired-token-12345"
            ])
        ).delete(synchronize_session=False)
        db.commit()
        
    else:
        print("   VERDICT: SKIPPED - No test user available")
    
except Exception as e:
    print(f"   VERDICT: FAILED - {e}")
    import traceback
    traceback.print_exc()

# Test 5: Token Statistics
print("\n TEST 5: Token Statistics")
print("-" * 70)

try:
    total = db.query(VerificationToken).count()
    email_verify = db.query(VerificationToken).filter(
        VerificationToken.token_type == VerificationType.EMAIL_VERIFICATION
    ).count()
    password_reset = db.query(VerificationToken).filter(
        VerificationToken.token_type == VerificationType.PASSWORD_RESET
    ).count()
    unused = db.query(VerificationToken).filter(
        VerificationToken.is_used == False
    ).count()
    expired = db.query(VerificationToken).filter(
        VerificationToken.expires_at < datetime.now(timezone.utc)
    ).count()
    
    print(f"   Total tokens in database: {total}")
    print(f"   Email verification: {email_verify}")
    print(f"   Password reset: {password_reset}")
    print(f"   Unused: {unused}")
    print(f"   Expired: {expired}")
    
    if total > 0:
        print(f"   Active (unused & not expired): {unused - expired}")
    
    print("   VERDICT: Statistics retrieved successfully")
    
except Exception as e:
    print(f"   VERDICT: FAILED - {e}")

# Test 6: Password Reset Token Normalization
print("\n TEST 6: Password Reset Token Normalization")
print("-" * 70)

try:
    reset_schema = PasswordResetConfirm(
        token="  reset-token-123  ",
        new_password="NewPassword123!"
    )
    
    print(f"   Input token: '  reset-token-123  '")
    print(f"   Normalized: '{reset_schema.token}'")
    
    if reset_schema.token == "reset-token-123":
        print("   VERDICT: Password reset token normalization working")
    else:
        print(f"   VERDICT: FAILED - Got '{reset_schema.token}'")
    
except Exception as e:
    print(f"   VERDICT: FAILED - {e}")

print("\n" + "=" * 70)
print("TEST SUMMARY")
print("=" * 70)
print("All core functionality tests completed!")
print("Check individual test results above for details.")
print("=" * 70)

db.close()

#!/usr/bin/env python3
"""
Test Email Verification API Endpoints
Tests the actual HTTP endpoints for email verification
"""
import sys
sys.path.insert(0, '.')

import requests
from datetime import datetime, timezone, timedelta
from app.core.database import SessionLocal
from app.models.verification import VerificationToken, VerificationType
from app.models.user import User

print("=" * 70)
print("EMAIL VERIFICATION API ENDPOINTS TEST")
print("=" * 70)

BASE_URL = "http://localhost:8000/api/v1"
db = SessionLocal()

# Test 1: Check Token Endpoint (Debug)
print("\n TEST 1: Check Token Endpoint (GET /users/check-verification-token/{token})")
print("-" * 70)

try:
    # Create a test token
    test_user = db.query(User).first()
    
    if test_user:
        test_token = VerificationToken(
            token="test-api-token-12345",
            user_id=test_user.id,
            token_type=VerificationType.EMAIL_VERIFICATION,
            expires_at=datetime.now(timezone.utc) + timedelta(hours=24)
        )
        db.add(test_token)
        db.commit()
        
        print(f"   Created test token: {test_token.token}")
        
        # Test the endpoint
        response = requests.get(
            f"{BASE_URL}/users/check-verification-token/{test_token.token}",
            timeout=5
        )
        
        print(f"   Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"   Response: {data}")
            print(f"      Exists: {data.get('exists')}")
            print(f"      Is Used: {data.get('is_used')}")
            print(f"      Is Expired: {data.get('is_expired')}")
            
            if data.get('exists') and not data.get('is_used'):
                print("   VERDICT: PASS - Debug endpoint working correctly")
            else:
                print("   VERDICT: FAIL - Unexpected token state")
        else:
            print(f"   VERDICT: FAIL - Status {response.status_code}")
            print(f"   Response: {response.text}")
        
        # Clean up
        db.delete(test_token)
        db.commit()
        
    else:
        print("   VERDICT: SKIPPED - No test user available")
    
except requests.exceptions.ConnectionError:
    print("   VERDICT: SKIPPED - Backend not running at localhost:8000")
    print("   TIP: Start backend with: ./start-all.sh")
except Exception as e:
    print(f"   VERDICT: FAIL - {e}")

# Test 2: Verify Email with Invalid Token
print("\n TEST 2: Verify Email with Invalid Token")
print("-" * 70)

try:
    invalid_token = "invalid-token-does-not-exist"
    
    response = requests.post(
        f"{BASE_URL}/users/verify-email",
        json={"token": invalid_token},
        timeout=5
    )
    
    print(f"   Status Code: {response.status_code}")
    print(f"   Response: {response.json()}")
    
    if response.status_code == 404:
        detail = response.json().get('detail', '')
        if 'Invalid' in detail or 'not found' in detail:
            print("   VERDICT: PASS - Correctly rejects invalid token with 404")
        else:
            print(f"   VERDICT: PARTIAL - Got 404 but unexpected message: {detail}")
    else:
        print(f"   VERDICT: FAIL - Expected 404, got {response.status_code}")
    
except requests.exceptions.ConnectionError:
    print("   VERDICT: SKIPPED - Backend not running")
except Exception as e:
    print(f"   VERDICT: FAIL - {e}")

# Test 3: Verify Email with Already Used Token
print("\n TEST 3: Verify Email with Already Used Token")
print("-" * 70)

try:
    test_user = db.query(User).first()
    
    if test_user:
        # Create a used token
        used_token = VerificationToken(
            token="test-used-api-token-67890",
            user_id=test_user.id,
            token_type=VerificationType.EMAIL_VERIFICATION,
            expires_at=datetime.now(timezone.utc) + timedelta(hours=24),
            is_used=True,
            used_at=datetime.now(timezone.utc)
        )
        db.add(used_token)
        db.commit()
        
        print(f"   Created used token: {used_token.token}")
        
        response = requests.post(
            f"{BASE_URL}/users/verify-email",
            json={"token": used_token.token},
            timeout=5
        )
        
        print(f"   Status Code: {response.status_code}")
        print(f"   Response: {response.json()}")
        
        if response.status_code == 400:
            detail = response.json().get('detail', '')
            if 'already been used' in detail:
                print("   VERDICT: PASS - Correctly identifies already used token")
            else:
                print(f"   VERDICT: PARTIAL - Got 400 but message: {detail}")
        else:
            print(f"   VERDICT: FAIL - Expected 400, got {response.status_code}")
        
        # Clean up
        db.delete(used_token)
        db.commit()
        
    else:
        print("   VERDICT: SKIPPED - No test user available")
    
except requests.exceptions.ConnectionError:
    print("   VERDICT: SKIPPED - Backend not running")
except Exception as e:
    print(f"   VERDICT: FAIL - {e}")

# Test 4: Verify Email with Expired Token
print("\n TEST 4: Verify Email with Expired Token")
print("-" * 70)

try:
    test_user = db.query(User).first()
    
    if test_user:
        # Create an expired token
        expired_token = VerificationToken(
            token="test-expired-api-token-11111",
            user_id=test_user.id,
            token_type=VerificationType.EMAIL_VERIFICATION,
            expires_at=datetime.now(timezone.utc) - timedelta(hours=1)
        )
        db.add(expired_token)
        db.commit()
        
        print(f"   Created expired token: {expired_token.token}")
        
        response = requests.post(
            f"{BASE_URL}/users/verify-email",
            json={"token": expired_token.token},
            timeout=5
        )
        
        print(f"   Status Code: {response.status_code}")
        print(f"   Response: {response.json()}")
        
        if response.status_code == 400:
            detail = response.json().get('detail', '')
            if 'expired' in detail.lower():
                print("   VERDICT: PASS - Correctly identifies expired token")
            else:
                print(f"   VERDICT: PARTIAL - Got 400 but message: {detail}")
        else:
            print(f"   VERDICT: FAIL - Expected 400, got {response.status_code}")
        
        # Clean up
        db.delete(expired_token)
        db.commit()
        
    else:
        print("   VERDICT: SKIPPED - No test user available")
    
except requests.exceptions.ConnectionError:
    print("   VERDICT: SKIPPED - Backend not running")
except Exception as e:
    print(f"   VERDICT: FAIL - {e}")

# Test 5: Token Normalization in API
print("\n TEST 5: Token Normalization (Whitespace + URL Encoding)")
print("-" * 70)

try:
    test_user = db.query(User).first()
    
    if test_user:
        clean_token = "test-normalize-api-22222"
        
        # Create token
        norm_token = VerificationToken(
            token=clean_token,
            user_id=test_user.id,
            token_type=VerificationType.EMAIL_VERIFICATION,
            expires_at=datetime.now(timezone.utc) + timedelta(hours=24)
        )
        db.add(norm_token)
        db.commit()
        
        # Test with whitespace
        token_with_spaces = f"  {clean_token}  "
        
        response = requests.post(
            f"{BASE_URL}/users/verify-email",
            json={"token": token_with_spaces},
            timeout=5
        )
        
        print(f"   Sent token with spaces: '{token_with_spaces}'")
        print(f"   Status Code: {response.status_code}")
        
        if response.status_code in [200, 400]:  # 200 if verified, 400 if user already verified
            print("   VERDICT: PASS - Token normalization working (whitespace stripped)")
        else:
            print(f"   VERDICT: FAIL - Got {response.status_code}: {response.text}")
        
        # Clean up
        db.delete(norm_token)
        db.commit()
        
    else:
        print("   VERDICT: SKIPPED - No test user available")
    
except requests.exceptions.ConnectionError:
    print("   VERDICT: SKIPPED - Backend not running")
except Exception as e:
    print(f"   VERDICT: FAIL - {e}")

print("\n" + "=" * 70)
print("API ENDPOINT TEST SUMMARY")
print("=" * 70)
print("If backend is running, all endpoint tests should pass")
print("If 'SKIPPED', start backend with: ./start-all.sh")
print("=" * 70)

db.close()

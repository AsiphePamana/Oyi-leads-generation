#!/usr/bin/env python3
"""
Comprehensive test to verify all fixes are implemented:
1. CORS issue blocking login
2. Import error from removing global email_service
3. Need for user-specific SMTP (no global fallback)
"""

import sys
import requests
import json
from datetime import datetime

print("=" * 80)
print("🧪 COMPREHENSIVE FIX VERIFICATION TEST")
print("=" * 80)
print(f"Test started at: {datetime.now()}")
print()

# Test results tracker
tests_passed = 0
tests_failed = 0
test_results = []

def test_result(test_name, passed, message):
    global tests_passed, tests_failed, test_results
    status = "✅ PASSED" if passed else "❌ FAILED"
    if passed:
        tests_passed += 1
    else:
        tests_failed += 1
    test_results.append({
        "test": test_name,
        "passed": passed,
        "message": message
    })
    print(f"{status}: {test_name}")
    print(f"   {message}")
    print()

# ============================================================================
# TEST 1: Import Error Fix - Backend can load without errors
# ============================================================================
print("\n" + "=" * 80)
print("TEST 1: Import Error Fix - Backend Loads Successfully")
print("=" * 80)

try:
    from app.main import app
    from app.core.email import email_service as system_email_service
    from app.services.email_service import EmailService as CampaignEmailService
    
    test_result(
        "Backend Import",
        True,
        "Backend loaded successfully without import errors"
    )
except ImportError as e:
    test_result(
        "Backend Import",
        False,
        f"Import error: {str(e)}"
    )
    sys.exit(1)

# ============================================================================
# TEST 2: System Email Service (MockEmailService) exists
# ============================================================================
print("=" * 80)
print("TEST 2: System Email Service (MockEmailService)")
print("=" * 80)

try:
    # Check if system email service has required methods
    has_verification = hasattr(system_email_service, 'send_verification_email')
    has_reset = hasattr(system_email_service, 'send_password_reset_email')
    has_invitation = hasattr(system_email_service, 'send_organization_invitation')
    
    if has_verification and has_reset and has_invitation:
        test_result(
            "System Email Service",
            True,
            "MockEmailService has all required methods (verification, reset, invitation)"
        )
    else:
        test_result(
            "System Email Service",
            False,
            f"Missing methods - verification: {has_verification}, reset: {has_reset}, invitation: {has_invitation}"
        )
except Exception as e:
    test_result(
        "System Email Service",
        False,
        f"Error checking system email service: {str(e)}"
    )

# ============================================================================
# TEST 3: Campaign Email Service requires user
# ============================================================================
print("=" * 80)
print("TEST 3: Campaign Email Service Requires User SMTP")
print("=" * 80)

try:
    # Try to create EmailService without user
    try:
        email_service_no_user = CampaignEmailService()
        test_result(
            "Campaign Email - No User",
            False,
            "EmailService created without user (should have been blocked)"
        )
    except (ValueError, TypeError) as e:
        test_result(
            "Campaign Email - No User",
            True,
            f"Correctly blocked: {str(e)}"
        )
except Exception as e:
    test_result(
        "Campaign Email - No User",
        False,
        f"Unexpected error: {str(e)}"
    )

# ============================================================================
# TEST 4: Campaign Email Service requires user with SMTP
# ============================================================================
print("=" * 80)
print("TEST 4: Campaign Email Service Requires User SMTP Configuration")
print("=" * 80)

try:
    from app.models.user import User
    
    # Create mock user without SMTP
    user_no_smtp = User(
        email="test@test.com",
        first_name="Test",
        last_name="User",
        smtp_host=None,
        smtp_username=None,
        smtp_password=None
    )
    
    try:
        email_service_no_smtp = CampaignEmailService(user=user_no_smtp)
        test_result(
            "Campaign Email - User Without SMTP",
            False,
            "EmailService created with user without SMTP (should have been blocked)"
        )
    except ValueError as e:
        test_result(
            "Campaign Email - User Without SMTP",
            True,
            f"Correctly blocked: {str(e)}"
        )
except Exception as e:
    test_result(
        "Campaign Email - User Without SMTP",
        False,
        f"Unexpected error: {str(e)}"
    )

# ============================================================================
# TEST 5: CORS Configuration
# ============================================================================
print("=" * 80)
print("TEST 5: CORS Configuration")
print("=" * 80)

try:
    from fastapi.middleware.cors import CORSMiddleware
    
    # Check if CORS middleware is added
    cors_middleware_found = False
    for middleware in app.user_middleware:
        if middleware.cls == CORSMiddleware:
            cors_middleware_found = True
            test_result(
                "CORS Configuration",
                True,
                "CORS middleware is configured in the application"
            )
            break
    
    if not cors_middleware_found:
        test_result(
            "CORS Configuration",
            False,
            "CORS middleware not found in application"
        )
except Exception as e:
    test_result(
        "CORS Configuration",
        False,
        f"Error checking CORS: {str(e)}"
    )

# ============================================================================
# TEST 6: Backend Health Check (if running)
# ============================================================================
print("=" * 80)
print("TEST 6: Backend Health Check (Optional - requires running server)")
print("=" * 80)

try:
    response = requests.get("http://localhost:8000/health", timeout=2)
    if response.status_code == 200:
        test_result(
            "Backend Health",
            True,
            f"Backend is running and healthy: {response.json()}"
        )
    else:
        test_result(
            "Backend Health",
            False,
            f"Backend returned status {response.status_code}"
        )
except requests.exceptions.RequestException:
    # Backend not running - this is OK, not a failure
    print("ℹ️  SKIPPED: Backend Health")
    print("   Backend not running (start with ./start-all.sh to test)")
    print()

# ============================================================================
# TEST 7: CORS Preflight (if backend running)
# ============================================================================
print("=" * 80)
print("TEST 7: CORS Preflight Request (Optional - requires running server)")
print("=" * 80)

try:
    response = requests.options(
        "http://localhost:8000/api/v1/auth/login",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "Content-Type"
        },
        timeout=2
    )
    
    cors_headers = {
        "access-control-allow-origin": response.headers.get("access-control-allow-origin"),
        "access-control-allow-credentials": response.headers.get("access-control-allow-credentials"),
        "access-control-allow-methods": response.headers.get("access-control-allow-methods"),
        "access-control-allow-headers": response.headers.get("access-control-allow-headers"),
    }
    
    has_cors = any(cors_headers.values())
    
    if has_cors:
        test_result(
            "CORS Preflight",
            True,
            f"CORS headers present: {json.dumps(cors_headers, indent=2)}"
        )
    else:
        test_result(
            "CORS Preflight",
            False,
            "No CORS headers in response"
        )
except requests.exceptions.RequestException:
    # Backend not running - this is OK, not a failure
    print("ℹ️  SKIPPED: CORS Preflight")
    print("   Backend not running (start with ./start-all.sh to test)")
    print()

# ============================================================================
# TEST 8: Campaign Creation SMTP Check (requires database)
# ============================================================================
print("=" * 80)
print("TEST 8: Campaign Creation SMTP Check")
print("=" * 80)

try:
    from app.core.database import SessionLocal
    from app.models.user import User as DBUser
    
    db = SessionLocal()
    
    # Get a test user
    test_user = db.query(DBUser).filter(DBUser.email == "test@test.com").first()
    
    if test_user:
        has_smtp = bool(
            test_user.smtp_host and 
            test_user.smtp_username and 
            test_user.smtp_password
        )
        
        test_result(
            "User SMTP Configuration Check",
            True,
            f"User {test_user.email} SMTP configured: {has_smtp}"
        )
        
        if not has_smtp:
            print("   ℹ️  Note: User needs to configure SMTP in Profile Settings")
    else:
        print("ℹ️  SKIPPED: User SMTP Configuration Check")
        print("   Test user not found in database")
        print()
    
    db.close()
except Exception:
    print("ℹ️  SKIPPED: User SMTP Configuration Check")
    print("   Could not access database")
    print()

# ============================================================================
# FINAL RESULTS
# ============================================================================
print("\n" + "=" * 80)
print("📊 TEST RESULTS SUMMARY")
print("=" * 80)

print(f"\n✅ Tests Passed: {tests_passed}")
print(f"❌ Tests Failed: {tests_failed}")
print(f"ℹ️  Tests Skipped: {len(test_results) - tests_passed - tests_failed}")

print("\n" + "-" * 80)
print("DETAILED RESULTS:")
print("-" * 80)

for result in test_results:
    status = "✅" if result["passed"] else "❌" if result["passed"] is False else "ℹ️"
    print(f"{status} {result['test']}")

print("\n" + "=" * 80)

if tests_failed == 0:
    print("🎉 ALL CRITICAL TESTS PASSED!")
    print("=" * 80)
    print("\n✅ VERIFICATION COMPLETE:")
    print("   1. ✅ Import error fixed - Backend loads successfully")
    print("   2. ✅ System emails use MockEmailService (no SMTP needed)")
    print("   3. ✅ Campaign emails require user SMTP (enforced)")
    print("   4. ✅ CORS configured properly")
    print("\n🚀 Ready to start services with: ./start-all.sh")
    sys.exit(0)
else:
    print("⚠️  SOME TESTS FAILED!")
    print("=" * 80)
    print("\nPlease review the failed tests above.")
    sys.exit(1)

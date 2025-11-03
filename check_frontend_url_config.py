#!/usr/bin/env python3
"""
Check FRONTEND_URL Configuration
This script verifies if the FRONTEND_URL is correctly configured for your environment
"""

import os
import sys
from app.core.config import settings

def check_frontend_url():
    """Check and validate FRONTEND_URL configuration"""
    
    print("=" * 70)
    print("🔍 FRONTEND_URL CONFIGURATION CHECK")
    print("=" * 70)
    print()
    
    # Get current FRONTEND_URL
    frontend_url = settings.FRONTEND_URL
    print(f"📍 Current FRONTEND_URL: {frontend_url}")
    print()
    
    # Check environment variable
    env_frontend_url = os.getenv("FRONTEND_URL")
    if env_frontend_url:
        print(f"✅ Environment variable set: {env_frontend_url}")
    else:
        print(f"⚠️  Environment variable NOT set, using default: {frontend_url}")
    print()
    
    # Analyze the URL
    print("=" * 70)
    print("📊 ANALYSIS")
    print("=" * 70)
    print()
    
    issues = []
    warnings = []
    
    # Check for localhost
    if "localhost" in frontend_url.lower() or "127.0.0.1" in frontend_url:
        issues.append("❌ CRITICAL: FRONTEND_URL points to localhost!")
        issues.append("   This will break verification emails in production.")
        issues.append("   Users won't be able to verify their emails.")
    
    # Check for local IP
    if frontend_url.startswith("http://192.168.") or frontend_url.startswith("http://10."):
        issues.append("❌ CRITICAL: FRONTEND_URL points to local network IP!")
        issues.append("   This will only work on your local network.")
        issues.append("   Production users won't be able to access verification links.")
    
    # Check for production URL
    if "oyi-frontend" in frontend_url.lower() and "onrender.com" in frontend_url.lower():
        print("✅ CORRECT: FRONTEND_URL points to production Render deployment")
        print()
    
    # Check for HTTPS in production
    if not frontend_url.startswith("http://localhost") and not frontend_url.startswith("https://"):
        warnings.append("⚠️  WARNING: Production URL should use HTTPS")
    
    # Display issues
    if issues:
        print("🚨 ISSUES FOUND:")
        print()
        for issue in issues:
            print(issue)
        print()
    
    if warnings:
        print("⚠️  WARNINGS:")
        print()
        for warning in warnings:
            print(warning)
        print()
    
    # Recommendations
    print("=" * 70)
    print("💡 RECOMMENDATIONS")
    print("=" * 70)
    print()
    
    if issues or "localhost" in frontend_url or "192.168." in frontend_url:
        print("For PRODUCTION (Render):")
        print("  Set environment variable in Render Dashboard:")
        print("  FRONTEND_URL=https://oyi-frontend-v2r6.onrender.com")
        print()
        print("For LOCAL DEVELOPMENT:")
        print("  In your .env file:")
        print("  FRONTEND_URL=http://localhost:3000")
        print()
        print("For LOCAL NETWORK TESTING:")
        print("  In your .env file:")
        print(f"  FRONTEND_URL={frontend_url}")
        print()
    else:
        print("✅ Configuration looks good!")
        print()
    
    # Test verification URL generation
    print("=" * 70)
    print("🧪 TEST VERIFICATION URL GENERATION")
    print("=" * 70)
    print()
    
    test_token = "abc123-test-token-xyz789"
    verification_url = f"{frontend_url}/verify-email?token={test_token}"
    
    print(f"Sample verification URL that would be sent in emails:")
    print(f"  {verification_url}")
    print()
    
    if "localhost" in verification_url or "192.168." in verification_url:
        print("❌ This URL will NOT work for users outside your network!")
    else:
        print("✅ This URL should work for all users")
    
    print()
    print("=" * 70)
    
    # Return status
    return len(issues) == 0

if __name__ == "__main__":
    try:
        is_valid = check_frontend_url()
        sys.exit(0 if is_valid else 1)
    except Exception as e:
        print(f"\n❌ Error checking configuration: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

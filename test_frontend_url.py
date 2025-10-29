#!/usr/bin/env python3
"""Quick test to check what FRONTEND_URL is set to"""

from app.core.config import settings

print("=" * 50)
print("FRONTEND_URL Configuration Check")
print("=" * 50)
print(f"FRONTEND_URL: {settings.FRONTEND_URL}")
print("")
print("Expected: https://oyi-frontend-v2r6.onrender.com")
print("")

if "localhost" in settings.FRONTEND_URL:
    print("❌ ERROR: FRONTEND_URL is set to localhost!")
    print("   Verification emails will have broken links!")
    print("")
    print("Fix: Set environment variable on Render:")
    print('   FRONTEND_URL=https://oyi-frontend-v2r6.onrender.com')
elif "oyi-frontend" in settings.FRONTEND_URL:
    print("✅ CORRECT: FRONTEND_URL points to production")
else:
    print("⚠️  WARNING: Unknown FRONTEND_URL")

print("=" * 50)

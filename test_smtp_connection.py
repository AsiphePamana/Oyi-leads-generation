#!/usr/bin/env python3
"""Test SMTP connection with your custom settings"""

from app.services.email_service import email_service
from app.core.config import settings

print("=" * 60)
print("Testing SMTP Connection")
print("=" * 60)
print()

print(f"SMTP Host: {settings.SMTP_HOST}")
print(f"SMTP Port: {settings.SMTP_PORT}")
print(f"SMTP Username: {settings.SMTP_USERNAME}")
print(f"SMTP Password: {'*' * len(settings.SMTP_PASSWORD)}")
print(f"Use TLS: {settings.SMTP_USE_TLS}")
print(f"Use SSL: {settings.SMTP_USE_SSL}")
print(f"From: {settings.EMAIL_FROM_ADDRESS}")
print()

print("Testing connection...")
result = email_service.test_email_connection()

if result["success"]:
    print("✓ SUCCESS! SMTP connection working!")
    print()
    print("Your email infrastructure is ready to send emails!")
else:
    print(f"✗ FAILED: {result.get('error', 'Unknown error')}")
    print()
    print("Common issues:")
    print("  - Check username and password")
    print("  - Verify TLS/SSL settings")
    print("  - Check firewall/network")
    print("  - Try with TLS=false if port 587 doesn't work")

#!/usr/bin/env python3
"""
Send a test email using your SMTP configuration
"""

from app.services.email_service import email_service
from app.core.config import settings

print("=" * 60)
print("Send Test Email")
print("=" * 60)
print()

# Get recipient email
recipient = input("Enter recipient email address: ").strip()
if not recipient:
    print("✗ No email address provided")
    exit(1)

print()
print(f"Sending test email to: {recipient}")
print(f"From: {settings.EMAIL_FROM_ADDRESS}")
print()

# Send test email
result = email_service.send_email_sync(
    to_email=recipient,
    to_name="Test Recipient",
    subject="🎉 Test Email from Oyi Lead Generator",
    html_content="""
        <html>
        <body style="font-family: Arial, sans-serif; padding: 20px;">
            <h1 style="color: #2563eb;">Hello from Oyi! 👋</h1>
            
            <p>This is a test email from your Oyi Lead Generator system.</p>
            
            <p>If you're reading this, your email infrastructure is working perfectly!</p>
            
            <div style="background: #f3f4f6; padding: 15px; border-radius: 5px; margin: 20px 0;">
                <strong>Configuration Details:</strong>
                <ul>
                    <li>SMTP Host: mail.sics.co.za</li>
                    <li>From: asiphe.pamana@sics.co.za</li>
                    <li>Status: ✅ Operational</li>
                </ul>
            </div>
            
            <p>You can now:</p>
            <ul>
                <li>Create email templates</li>
                <li>Set up email campaigns</li>
                <li>Send emails to your leads</li>
                <li>Track opens and clicks</li>
            </ul>
            
            <hr style="margin: 30px 0; border: none; border-top: 1px solid #e5e7eb;">
            
            <p style="color: #6b7280; font-size: 14px;">
                Best regards,<br>
                <strong>Oyi Lead Generator Team</strong><br>
                Powered by mail.sics.co.za
            </p>
        </body>
        </html>
    """,
    text_content="""
Hello from Oyi!

This is a test email from your Oyi Lead Generator system.

If you're reading this, your email infrastructure is working perfectly!

Configuration Details:
- SMTP Host: mail.sics.co.za
- From: asiphe.pamana@sics.co.za
- Status: ✅ Operational

You can now:
- Create email templates
- Set up email campaigns
- Send emails to your leads
- Track opens and clicks

Best regards,
Oyi Lead Generator Team
Powered by mail.sics.co.za
    """
)

print()
if result["success"]:
    print("✓ SUCCESS! Email sent successfully!")
    print()
    print(f"Timestamp: {result['timestamp']}")
    if result.get('message_id'):
        print(f"Message ID: {result['message_id']}")
    print()
    print("Check your inbox (and spam folder) for the test email.")
else:
    print(f"✗ FAILED: {result.get('error', 'Unknown error')}")
    print()
    print("Troubleshooting:")
    print("  - Verify recipient email address")
    print("  - Check SMTP credentials")
    print("  - Review server logs")

#!/usr/bin/env python3
"""
Interactive configuration script for Oyi Lead Generation
Helps configure SMTP and OpenAI API keys
"""
import os
import re
from pathlib import Path

def update_env_file(key: str, value: str):
    """Update a key in the .env file"""
    env_path = Path(__file__).parent.parent / '.env'
    
    if not env_path.exists():
        print(f"❌ .env file not found at {env_path}")
        return False
    
    # Read current content
    with open(env_path, 'r') as f:
        content = f.read()
    
    # Update the key
    pattern = f'^{re.escape(key)}=.*$'
    replacement = f'{key}={value}'
    
    if re.search(pattern, content, re.MULTILINE):
        new_content = re.sub(pattern, replacement, content, flags=re.MULTILINE)
    else:
        # Key doesn't exist, append it
        new_content = content + f'\n{replacement}\n'
    
    # Write back
    with open(env_path, 'w') as f:
        f.write(new_content)
    
    return True

def configure_smtp():
    """Configure SMTP settings"""
    print("\n" + "="*60)
    print("📧 SMTP EMAIL CONFIGURATION")
    print("="*60)
    
    print("\nChoose your email provider:")
    print("1. Gmail (recommended for testing)")
    print("2. SendGrid (recommended for production)")
    print("3. Mailgun")
    print("4. Custom SMTP")
    print("5. Skip for now")
    
    choice = input("\nEnter choice (1-5): ").strip()
    
    if choice == '5':
        print("⏭️  Skipping SMTP configuration")
        return
    
    if choice == '1':
        # Gmail
        print("\n📝 Gmail Configuration:")
        print("   1. Go to: https://myaccount.google.com/apppasswords")
        print("   2. Generate an App Password")
        print("   3. Enter details below:\n")
        
        email = input("Gmail address: ").strip()
        app_password = input("App password (16 chars, no spaces): ").strip().replace(' ', '')
        
        update_env_file('SMTP_HOST', 'smtp.gmail.com')
        update_env_file('SMTP_PORT', '587')
        update_env_file('SMTP_USERNAME', email)
        update_env_file('SMTP_PASSWORD', app_password)
        update_env_file('SMTP_USE_TLS', 'true')
        update_env_file('SMTP_USE_SSL', 'false')
        update_env_file('EMAIL_FROM_NAME', 'SICS Digital Agency')
        update_env_file('EMAIL_FROM_ADDRESS', email)
        update_env_file('EMAIL_REPLY_TO', email)
        
        print(f"\n✅ Gmail SMTP configured for: {email}")
    
    elif choice == '2':
        # SendGrid
        print("\n📝 SendGrid Configuration:")
        api_key = input("SendGrid API Key: ").strip()
        from_email = input("From email address: ").strip()
        
        update_env_file('SMTP_HOST', 'smtp.sendgrid.net')
        update_env_file('SMTP_PORT', '587')
        update_env_file('SMTP_USERNAME', 'apikey')
        update_env_file('SMTP_PASSWORD', api_key)
        update_env_file('SMTP_USE_TLS', 'true')
        update_env_file('SMTP_USE_SSL', 'false')
        update_env_file('EMAIL_FROM_ADDRESS', from_email)
        
        print(f"\n✅ SendGrid SMTP configured")
    
    elif choice == '3':
        # Mailgun
        print("\n📝 Mailgun Configuration:")
        smtp_user = input("SMTP Username: ").strip()
        smtp_pass = input("SMTP Password: ").strip()
        from_email = input("From email address: ").strip()
        
        update_env_file('SMTP_HOST', 'smtp.mailgun.org')
        update_env_file('SMTP_PORT', '587')
        update_env_file('SMTP_USERNAME', smtp_user)
        update_env_file('SMTP_PASSWORD', smtp_pass)
        update_env_file('SMTP_USE_TLS', 'true')
        update_env_file('EMAIL_FROM_ADDRESS', from_email)
        
        print(f"\n✅ Mailgun SMTP configured")
    
    elif choice == '4':
        # Custom
        print("\n📝 Custom SMTP Configuration:")
        host = input("SMTP Host: ").strip()
        port = input("SMTP Port (usually 587): ").strip()
        username = input("SMTP Username: ").strip()
        password = input("SMTP Password: ").strip()
        use_tls = input("Use TLS? (y/n): ").strip().lower() == 'y'
        
        update_env_file('SMTP_HOST', host)
        update_env_file('SMTP_PORT', port)
        update_env_file('SMTP_USERNAME', username)
        update_env_file('SMTP_PASSWORD', password)
        update_env_file('SMTP_USE_TLS', 'true' if use_tls else 'false')
        
        print(f"\n✅ Custom SMTP configured")

def configure_openai():
    """Configure OpenAI API"""
    print("\n" + "="*60)
    print("🤖 OPENAI API CONFIGURATION")
    print("="*60)
    
    print("\nTo get your OpenAI API key:")
    print("1. Go to: https://platform.openai.com/api-keys")
    print("2. Click 'Create new secret key'")
    print("3. Copy the key (starts with 'sk-')")
    print("4. Paste below:\n")
    
    skip = input("Skip OpenAI configuration? (y/n): ").strip().lower()
    if skip == 'y':
        print("⏭️  Skipping OpenAI configuration")
        return
    
    api_key = input("OpenAI API Key (sk-...): ").strip()
    
    if not api_key.startswith('sk-'):
        print("⚠️  Warning: API key should start with 'sk-'")
        confirm = input("Continue anyway? (y/n): ").strip().lower()
        if confirm != 'y':
            print("❌ Cancelled")
            return
    
    update_env_file('OPENAI_API_KEY', api_key)
    print("\n✅ OpenAI API key configured")

def test_smtp():
    """Test SMTP connection"""
    print("\n" + "="*60)
    print("🧪 TESTING SMTP CONNECTION")
    print("="*60)
    
    test = input("\nDo you want to send a test email? (y/n): ").strip().lower()
    if test != 'y':
        return
    
    to_email = input("Send test email to: ").strip()
    
    print("\n🔄 Sending test email...")
    print("   (This will use the configured SMTP settings)")
    
    # Import here to avoid issues if not configured
    try:
        import sys
        sys.path.insert(0, str(Path(__file__).parent.parent))
        
        from app.core.config import settings
        import smtplib
        from email.mime.text import MIMEText
        from email.mime.multipart import MIMEMultipart
        
        # Create message
        msg = MIMEMultipart()
        msg['From'] = settings.EMAIL_FROM_ADDRESS
        msg['To'] = to_email
        msg['Subject'] = "Test Email from Oyi Lead Generator"
        
        body = """
        <html>
        <body>
            <h2>✅ SMTP Configuration Successful!</h2>
            <p>This is a test email from your Oyi Lead Generation system.</p>
            <p>Your email configuration is working correctly.</p>
            <br>
            <p><strong>Powered by SICS Digital Agency</strong></p>
        </body>
        </html>
        """
        
        msg.attach(MIMEText(body, 'html'))
        
        # Send email
        server = smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT)
        server.starttls()
        server.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
        server.send_message(msg)
        server.quit()
        
        print(f"\n✅ Test email sent successfully to {to_email}!")
        print("   Check your inbox (and spam folder)")
        
    except Exception as e:
        print(f"\n❌ Failed to send test email: {e}")
        print("   Please check your SMTP credentials")

def main():
    print("\n" + "="*60)
    print("🚀 OYI LEAD GENERATOR - SERVICE CONFIGURATION")
    print("="*60)
    
    print("\nThis script will help you configure:")
    print("  1. SMTP Email Settings (for email campaigns)")
    print("  2. OpenAI API Key (for AI features)")
    
    input("\nPress Enter to continue...")
    
    # Configure SMTP
    configure_smtp()
    
    # Configure OpenAI
    configure_openai()
    
    # Test SMTP
    test_smtp()
    
    print("\n" + "="*60)
    print("✅ CONFIGURATION COMPLETE!")
    print("="*60)
    print("\n📝 Next steps:")
    print("   1. Restart the backend server to load new settings")
    print("   2. Test email campaigns in the dashboard")
    print("   3. Test AI email generation")
    print("\n🔄 To restart backend:")
    print("   pkill -f uvicorn && uvicorn app.main:app --reload")
    print("\n")

if __name__ == "__main__":
    main()

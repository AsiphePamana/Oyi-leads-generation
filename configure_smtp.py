#!/usr/bin/env python3
"""
SMTP Configuration Script for OYI Lead Generation
This script configures SMTP settings for a user to enable email sending.
"""

from app.core.database import SessionLocal
from app.models.user import User
from app.core.security import get_password_hash

def configure_smtp(email: str, smtp_config: dict):
    """Configure SMTP settings for a user"""
    db = SessionLocal()
    
    try:
        user = db.query(User).filter(User.email == email).first()
        
        if not user:
            print(f"❌ User {email} not found")
            return False
        
        # Update SMTP settings
        user.smtp_host = smtp_config.get('host')
        user.smtp_port = smtp_config.get('port', 587)
        user.smtp_username = smtp_config.get('username')
        user.smtp_password = smtp_config.get('password')  # Should be encrypted in production
        user.smtp_use_tls = smtp_config.get('use_tls', True)
        
        db.commit()
        
        print(f"✅ SMTP configured for {email}")
        print(f"   Host: {user.smtp_host}")
        print(f"   Port: {user.smtp_port}")
        print(f"   Username: {user.smtp_username}")
        print(f"   TLS: {user.smtp_use_tls}")
        
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        db.rollback()
        return False
    finally:
        db.close()

if __name__ == "__main__":
    import sys
    
    print("=== SMTP Configuration Tool ===\n")
    print("Choose your email provider:")
    print("1. Gmail (recommended for testing)")
    print("2. Outlook/Office365")
    print("3. SendGrid")
    print("4. Custom SMTP")
    print()
    
    choice = input("Enter choice (1-4): ").strip()
    
    if choice == "1":
        # Gmail Configuration
        print("\n📧 Gmail Configuration")
        print("Note: You need to use an App Password, not your regular Gmail password")
        print("To generate an App Password:")
        print("  1. Go to: https://myaccount.google.com/apppasswords")
        print("  2. Select 'Mail' and 'Other (Custom name)'")
        print("  3. Name it 'OYI Lead Generation'")
        print("  4. Copy the 16-character password\n")
        
        email = input("Your email address: ").strip()
        gmail_address = input("Gmail address to send from: ").strip()
        app_password = input("Gmail App Password (16 chars): ").strip()
        
        smtp_config = {
            'host': 'smtp.gmail.com',
            'port': 587,
            'username': gmail_address,
            'password': app_password,
            'use_tls': True
        }
        
        configure_smtp(email, smtp_config)
        
    elif choice == "2":
        # Outlook Configuration
        print("\n📧 Outlook/Office365 Configuration")
        
        email = input("Your email address: ").strip()
        outlook_address = input("Outlook email address: ").strip()
        password = input("Outlook password: ").strip()
        
        smtp_config = {
            'host': 'smtp-mail.outlook.com',
            'port': 587,
            'username': outlook_address,
            'password': password,
            'use_tls': True
        }
        
        configure_smtp(email, smtp_config)
        
    elif choice == "3":
        # SendGrid Configuration
        print("\n📧 SendGrid Configuration")
        print("Note: Get your API key from: https://app.sendgrid.com/settings/api_keys\n")
        
        email = input("Your email address: ").strip()
        api_key = input("SendGrid API Key: ").strip()
        from_email = input("Sender email (verified in SendGrid): ").strip()
        
        smtp_config = {
            'host': 'smtp.sendgrid.net',
            'port': 587,
            'username': 'apikey',  # SendGrid uses 'apikey' as username
            'password': api_key,
            'use_tls': True
        }
        
        configure_smtp(email, smtp_config)
        
    elif choice == "4":
        # Custom SMTP
        print("\n📧 Custom SMTP Configuration")
        
        email = input("Your email address: ").strip()
        host = input("SMTP Host: ").strip()
        port = int(input("SMTP Port (usually 587 or 465): ").strip())
        username = input("SMTP Username: ").strip()
        password = input("SMTP Password: ").strip()
        use_tls = input("Use TLS? (y/n): ").strip().lower() == 'y'
        
        smtp_config = {
            'host': host,
            'port': port,
            'username': username,
            'password': password,
            'use_tls': use_tls
        }
        
        configure_smtp(email, smtp_config)
        
    else:
        print("❌ Invalid choice")
        sys.exit(1)
    
    print("\n✅ SMTP configuration complete!")
    print("You can now create and send email campaigns.")

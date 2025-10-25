#!/usr/bin/env python3
"""
Email Sending Diagnostic Tool
Checks why emails are not being sent and provides fixes
"""

from app.core.database import SessionLocal
from app.models.user import User
from app.models.email_send import EmailSend, EmailStatus
from app.models.campaign import Campaign
import smtplib
from email.mime.text import MIMEText

def check_smtp_config(user_email):
    """Check user's SMTP configuration"""
    db = SessionLocal()
    user = db.query(User).filter(User.email == user_email).first()
    
    print('=' * 80)
    print('📧 SMTP CONFIGURATION CHECK')
    print('=' * 80)
    print()
    
    if not user:
        print(f'❌ User {user_email} not found')
        return False
    
    print(f'✅ User: {user.email}')
    print()
    print('SMTP Settings:')
    print(f'  Host:     {user.smtp_host or "❌ Not configured"}')
    print(f'  Port:     {user.smtp_port or "❌ Not configured"}')
    print(f'  Username: {user.smtp_username or "❌ Not configured"}')
    print(f'  Password: {"✅ Set" if user.smtp_password else "❌ Not set"}')
    print(f'  Use TLS:  {user.smtp_use_tls}')
    print(f'  From:     {user.email_from_address or user.email}')
    print()
    
    if not all([user.smtp_host, user.smtp_port, user.smtp_username, user.smtp_password]):
        print('❌ SMTP configuration incomplete!')
        print('   → Go to Settings and configure email settings')
        return False
    
    db.close()
    return True

def check_failed_emails():
    """Check for failed email sends"""
    db = SessionLocal()
    
    print('=' * 80)
    print('📨 EMAIL SEND STATUS')
    print('=' * 80)
    print()
    
    # Count by status
    status_counts = {}
    for status in EmailStatus:
        count = db.query(EmailSend).filter(EmailSend.status == status).count()
        if count > 0:
            status_counts[status.value] = count
    
    if not status_counts:
        print('No email sends found')
        return
    
    print('Email Status Summary:')
    for status, count in status_counts.items():
        icon = '✅' if status in ['sent', 'delivered', 'opened', 'clicked'] else '⚠️'
        print(f'  {icon} {status.upper()}: {count}')
    print()
    
    # Show pending/failed details
    pending = db.query(EmailSend).filter(
        EmailSend.status.in_([EmailStatus.PENDING, EmailStatus.FAILED])
    ).all()
    
    if pending:
        print(f'⚠️  {len(pending)} emails need attention:')
        for email in pending[:5]:  # Show first 5
            campaign = db.query(Campaign).filter(Campaign.id == email.campaign_id).first()
            print(f'   [{email.id}] Campaign: {campaign.name if campaign else "Unknown"}')
            print(f'       To: {email.recipient_email}')
            print(f'       Status: {email.status}')
            print(f'       Retries: {email.retry_count}')
            if email.error_message:
                print(f'       Error: {email.error_message[:100]}')
            print()
    
    db.close()

def test_smtp_connection(user_email):
    """Test SMTP connection with user's settings"""
    db = SessionLocal()
    user = db.query(User).filter(User.email == user_email).first()
    
    if not user:
        print(f'❌ User {user_email} not found')
        return False
    
    print('=' * 80)
    print('🔌 TESTING SMTP CONNECTION')
    print('=' * 80)
    print()
    
    try:
        print(f'Connecting to {user.smtp_host}:{user.smtp_port}...')
        server = smtplib.SMTP(user.smtp_host, user.smtp_port, timeout=10)
        
        print('Starting TLS...')
        server.starttls()
        
        print('Authenticating...')
        server.login(user.smtp_username, user.smtp_password)
        
        print()
        print('✅ SUCCESS! SMTP connection working perfectly')
        print('   Emails should send without issues')
        print()
        
        server.quit()
        return True
        
    except smtplib.SMTPAuthenticationError as e:
        print()
        print('❌ AUTHENTICATION FAILED')
        print(f'   Error: {e}')
        print()
        print('💡 FIX:')
        print('   1. Go to Settings → Email Configuration')
        print('   2. Update SMTP password')
        print('   3. Test connection')
        print()
        return False
        
    except smtplib.SMTPConnectError as e:
        print()
        print('❌ CONNECTION FAILED')
        print(f'   Error: {e}')
        print()
        print('💡 FIX:')
        print('   1. Check SMTP host and port')
        print('   2. Verify firewall allows SMTP')
        print()
        return False
        
    except Exception as e:
        print()
        print('❌ UNEXPECTED ERROR')
        print(f'   Error: {e}')
        print()
        return False
    
    finally:
        db.close()

def suggest_fixes():
    """Suggest fixes for common issues"""
    print('=' * 80)
    print('🔧 RECOMMENDED FIXES')
    print('=' * 80)
    print()
    print('1. UPDATE SMTP PASSWORD:')
    print('   → Go to Settings page')
    print('   → Update Email Configuration')
    print('   → Save and test')
    print()
    print('2. RETRY FAILED EMAILS:')
    print('   → Run: ./venv/bin/python retry_emails.py')
    print()
    print('3. USE GMAIL SMTP (Alternative):')
    print('   → Host: smtp.gmail.com')
    print('   → Port: 587')
    print('   → Password: Use App Password')
    print()
    print('4. CHECK CELERY LOGS:')
    print('   → Look for email sending errors')
    print('   → Verify workers are running')
    print()

if __name__ == '__main__':
    import sys
    
    user_email = sys.argv[1] if len(sys.argv) > 1 else 'billy@sics.co.za'
    
    print()
    print('🔍 EMAIL DIAGNOSTIC TOOL')
    print()
    
    # Run checks
    config_ok = check_smtp_config(user_email)
    print()
    
    check_failed_emails()
    print()
    
    if config_ok:
        test_smtp_connection(user_email)
        print()
    
    suggest_fixes()
    
    print('=' * 80)
    print('✅ DIAGNOSTIC COMPLETE')
    print('=' * 80)

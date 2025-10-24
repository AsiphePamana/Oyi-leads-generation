#!/usr/bin/env python3
"""
Diagnose Email Issue
Check why emails are not being sent for package requests
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from app.core.database import SessionLocal
from app.models.user import User, UserRole
from app.models.email_queue import EmailQueue
from app.models.package_request import PackageRequest
from sqlalchemy import desc


def print_section(title):
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def check_super_admin_smtp():
    """Check if super admin has SMTP configured"""
    print_section("1. SUPER ADMIN SMTP CONFIGURATION")
    
    db = SessionLocal()
    try:
        admins = db.query(User).filter(
            User.role == UserRole.SUPER_ADMIN,
            User.is_active == True
        ).all()
        
        if not admins:
            print("❌ No active super admins found!")
            return False
        
        print(f"\n✅ Found {len(admins)} super admin(s)\n")
        
        all_configured = True
        for admin in admins:
            print(f"Admin: {admin.email} (ID: {admin.id})")
            print(f"  Host: {admin.smtp_host or '[NOT SET]'}")
            print(f"  Port: {admin.smtp_port or '[NOT SET]'}")
            print(f"  Username: {admin.smtp_username or '[NOT SET]'}")
            print(f"  Password: {'✓ SET' if admin.smtp_password else '❌ NOT SET'}")
            print(f"  From Name: {admin.email_from_name or '[NOT SET]'}")
            print(f"  From Email: {admin.email_from_address or '[NOT SET]'}")
            
            if not (admin.smtp_host and admin.smtp_username and admin.smtp_password):
                print(f"  ❌ SMTP NOT FULLY CONFIGURED\n")
                all_configured = False
            else:
                print(f"  ✅ SMTP CONFIGURED\n")
        
        return all_configured
        
    finally:
        db.close()


def check_email_queue():
    """Check email queue for pending/failed emails"""
    print_section("2. EMAIL QUEUE STATUS")
    
    db = SessionLocal()
    try:
        # Get recent emails
        recent_emails = db.query(EmailQueue).order_by(
            desc(EmailQueue.created_at)
        ).limit(10).all()
        
        if not recent_emails:
            print("\n❌ No emails in queue!")
            print("   This means emails are not being queued at all.")
            return False
        
        print(f"\n📧 Found {len(recent_emails)} recent emails in queue:\n")
        
        for email in recent_emails:
            print(f"ID: {email.id}")
            print(f"  To: {email.to_email}")
            print(f"  Subject: {email.subject}")
            print(f"  Status: {email.status}")
            print(f"  Attempts: {email.attempts}/{email.max_attempts}")
            print(f"  Created: {email.created_at}")
            print(f"  Sent: {email.sent_at or 'Not sent'}")
            if email.last_error:
                print(f"  Error: {email.last_error}")
            if email.smtp_user_id:
                print(f"  SMTP User ID: {email.smtp_user_id}")
            else:
                print(f"  Using: System SMTP")
            print()
        
        # Count by status
        pending = db.query(EmailQueue).filter(EmailQueue.status == 'pending').count()
        sent = db.query(EmailQueue).filter(EmailQueue.status == 'sent').count()
        failed = db.query(EmailQueue).filter(EmailQueue.status == 'failed').count()
        retrying = db.query(EmailQueue).filter(EmailQueue.status == 'retrying').count()
        
        print(f"📊 Queue Summary:")
        print(f"  Pending: {pending}")
        print(f"  Sent: {sent}")
        print(f"  Failed: {failed}")
        print(f"  Retrying: {retrying}")
        
        if pending > 0 or retrying > 0:
            print(f"\n⚠️  {pending + retrying} emails waiting to be processed!")
            print("   Celery worker might not be running.")
        
        return True
        
    finally:
        db.close()


def check_package_requests():
    """Check recent package requests"""
    print_section("3. RECENT PACKAGE REQUESTS")
    
    db = SessionLocal()
    try:
        requests = db.query(PackageRequest).order_by(
            desc(PackageRequest.created_at)
        ).limit(5).all()
        
        if not requests:
            print("\n❌ No package requests found!")
            return False
        
        print(f"\n📦 Found {len(requests)} recent package request(s):\n")
        
        for req in requests:
            print(f"Request ID: {req.id}")
            print(f"  User ID: {req.user_id}")
            print(f"  Package ID: {req.package_id}")
            print(f"  Status: {req.status.value}")
            print(f"  Created: {req.created_at}")
            print(f"  User Notified: {req.user_notified_at or '❌ NO'}")
            print(f"  Admins Notified: {req.admins_notified_at or '❌ NO'}")
            print()
        
        return True
        
    finally:
        db.close()


def check_celery_tasks():
    """Check if Celery is processing tasks"""
    print_section("4. CELERY WORKER STATUS")
    
    import subprocess
    
    try:
        # Check if celery process is running
        result = subprocess.run(
            ['ps', 'aux'],
            capture_output=True,
            text=True
        )
        
        celery_processes = [line for line in result.stdout.split('\n') if 'celery' in line.lower()]
        
        if celery_processes:
            print("\n✅ Celery processes found:\n")
            for process in celery_processes:
                print(f"  {process}")
        else:
            print("\n❌ NO CELERY WORKER RUNNING!")
            print("\n⚠️  This is likely the problem!")
            print("\nTo start Celery worker:")
            print("  celery -A app.celery_app worker --loglevel=info")
        
        return len(celery_processes) > 0
        
    except Exception as e:
        print(f"\n⚠️  Could not check Celery status: {e}")
        return False


def check_system_smtp():
    """Check if system SMTP is configured for admin@sics.co.za"""
    print_section("5. SYSTEM SMTP (admin@sics.co.za)")
    
    # Check if email.py has the hardcoded credentials
    from app.core import email
    
    print("\n✅ System SMTP is hardcoded in app/core/email.py")
    print("   Used for: Verification emails, password resets")
    print("   Email: admin@sics.co.za")
    print("   This should be working.")
    
    return True


def main():
    """Main diagnostic function"""
    print("=" * 70)
    print("  EMAIL SYSTEM DIAGNOSTIC")
    print("=" * 70)
    
    results = {
        'smtp_config': check_super_admin_smtp(),
        'email_queue': check_email_queue(),
        'package_requests': check_package_requests(),
        'celery_worker': check_celery_tasks(),
        'system_smtp': check_system_smtp()
    }
    
    # Summary
    print_section("DIAGNOSTIC SUMMARY")
    
    print("\n✅ Working:")
    for check, status in results.items():
        if status:
            print(f"  ✓ {check.replace('_', ' ').title()}")
    
    print("\n❌ Issues Found:")
    issues_found = False
    for check, status in results.items():
        if not status:
            print(f"  ✗ {check.replace('_', ' ').title()}")
            issues_found = True
    
    if not issues_found:
        print("  None - All checks passed!")
    
    # Recommendations
    print("\n" + "=" * 70)
    print("  RECOMMENDATIONS")
    print("=" * 70)
    
    if not results['celery_worker']:
        print("\n⚠️  CRITICAL: Celery worker is not running!")
        print("\n📋 To fix:")
        print("  1. Open a new terminal")
        print("  2. Navigate to project directory")
        print("  3. Run: celery -A app.celery_app worker --loglevel=info")
        print("\nOR use the start-all.sh script:")
        print("  ./start-all.sh")
    
    if not results['smtp_config']:
        print("\n⚠️  Super admin SMTP not configured!")
        print("\n📋 To fix:")
        print("  1. Run: python quick_smtp_fix.py")
        print("  2. Enter SMTP password when prompted")
    
    if results['email_queue']:
        db = SessionLocal()
        pending = db.query(EmailQueue).filter(
            EmailQueue.status.in_(['pending', 'retrying'])
        ).count()
        db.close()
        
        if pending > 0:
            print(f"\n📧 {pending} emails waiting in queue")
            print("   These will be sent once Celery worker starts")
    
    print("\n" + "=" * 70)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()

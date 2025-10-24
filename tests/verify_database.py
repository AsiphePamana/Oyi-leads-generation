"""
Verify Database Tables Exist
Check that all Phase 1 tables were created successfully
"""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from sqlalchemy import create_engine, inspect
from app.core.config import settings

def verify_database_tables():
    """Verify all required tables exist"""
    print("🔍 Verifying Database Tables...")
    print(f"Database: {settings.DATABASE_URL.split('@')[1] if '@' in settings.DATABASE_URL else 'local'}")
    print()
    
    engine = create_engine(settings.DATABASE_URL)
    inspector = inspect(engine)
    
    # Get all tables
    tables = inspector.get_table_names()
    
    # Required tables from Phase 1
    required_tables = [
        'notifications',
        'email_queue',
        'package_request_audit_log',
        'package_requests',  # Should have new columns
        'users',
        'packages'
    ]
    
    print("📋 Checking Required Tables:")
    all_exist = True
    
    for table in required_tables:
        exists = table in tables
        status = "✅" if exists else "❌"
        print(f"  {status} {table}")
        
        if not exists:
            all_exist = False
    
    print()
    
    # Check package_requests columns
    if 'package_requests' in tables:
        print("🔍 Verifying package_requests enhanced columns:")
        columns = [col['name'] for col in inspector.get_columns('package_requests')]
        
        required_columns = [
            'approval_token',
            'token_expires_at',
            'request_ip',
            'request_user_agent',
            'approved_ip',
            'approved_user_agent',
            'rejection_reason',
            'user_notified_at',
            'admins_notified_at'
        ]
        
        for col in required_columns:
            exists = col in columns
            status = "✅" if exists else "❌"
            print(f"  {status} {col}")
            
            if not exists:
                all_exist = False
    
    print()
    
    # Check notifications columns
    if 'notifications' in tables:
        print("🔍 Verifying notifications table structure:")
        columns = [col['name'] for col in inspector.get_columns('notifications')]
        
        required_columns = [
            'id', 'user_id', 'type', 'title', 'message',
            'related_type', 'related_id', 'action_url', 'action_label',
            'is_read', 'read_at', 'created_at', 'expires_at'
        ]
        
        for col in required_columns:
            exists = col in columns
            status = "✅" if exists else "❌"
            print(f"  {status} {col}")
            
            if not exists:
                all_exist = False
    
    print()
    
    # Check email_queue columns
    if 'email_queue' in tables:
        print("🔍 Verifying email_queue table structure:")
        columns = [col['name'] for col in inspector.get_columns('email_queue')]
        
        required_columns = [
            'id', 'to_email', 'subject', 'body', 'html_body',
            'smtp_user_id', 'use_system_smtp', 'status', 'attempts',
            'max_attempts', 'last_error', 'priority', 'created_at',
            'scheduled_for', 'sent_at', 'next_retry_at'
        ]
        
        for col in required_columns:
            exists = col in columns
            status = "✅" if exists else "❌"
            print(f"  {status} {col}")
            
            if not exists:
                all_exist = False
    
    print()
    print("=" * 60)
    
    if all_exist:
        print("✅ ALL DATABASE TABLES AND COLUMNS VERIFIED!")
        print("=" * 60)
        return True
    else:
        print("❌ SOME TABLES OR COLUMNS ARE MISSING!")
        print("=" * 60)
        return False


if __name__ == "__main__":
    success = verify_database_tables()
    sys.exit(0 if success else 1)

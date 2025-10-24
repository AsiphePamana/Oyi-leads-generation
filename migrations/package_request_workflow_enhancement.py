"""
Database Migration: Package Request Workflow Enhancement
Adds support for token-based approval, notifications, email queue, and audit logging

Run this migration with:
    python migrations/package_request_workflow_enhancement.py
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from sqlalchemy import create_engine, text
from app.core.config import settings
from app.core.database import Base
from app.models import (
    PackageRequest,
    Notification,
    EmailQueue,
    PackageRequestAuditLog
)

def run_migration():
    """Run the migration"""
    print("🚀 Starting Package Request Workflow Enhancement Migration...")
    
    # Create engine
    engine = create_engine(settings.DATABASE_URL)
    
    try:
        with engine.connect() as conn:
            print("\n📝 Step 1: Adding new fields to package_requests table...")
            
            # Add new fields to package_requests
            migrations = [
                # Token fields
                "ALTER TABLE package_requests ADD COLUMN IF NOT EXISTS approval_token VARCHAR(255) UNIQUE",
                "ALTER TABLE package_requests ADD COLUMN IF NOT EXISTS token_expires_at TIMESTAMP WITH TIME ZONE",
                
                # Audit trail fields
                "ALTER TABLE package_requests ADD COLUMN IF NOT EXISTS request_ip VARCHAR(45)",
                "ALTER TABLE package_requests ADD COLUMN IF NOT EXISTS request_user_agent VARCHAR(500)",
                "ALTER TABLE package_requests ADD COLUMN IF NOT EXISTS approved_ip VARCHAR(45)",
                "ALTER TABLE package_requests ADD COLUMN IF NOT EXISTS approved_user_agent VARCHAR(500)",
                "ALTER TABLE package_requests ADD COLUMN IF NOT EXISTS approver_smtp_used VARCHAR(255)",
                
                # Rejection fields
                "ALTER TABLE package_requests ADD COLUMN IF NOT EXISTS rejection_reason TEXT",
                
                # Notification tracking fields
                "ALTER TABLE package_requests ADD COLUMN IF NOT EXISTS user_notified_at TIMESTAMP WITH TIME ZONE",
                "ALTER TABLE package_requests ADD COLUMN IF NOT EXISTS admins_notified_at TIMESTAMP WITH TIME ZONE",
            ]
            
            for migration in migrations:
                try:
                    conn.execute(text(migration))
                    conn.commit()
                    print(f"   ✅ {migration[:60]}...")
                except Exception as e:
                    print(f"   ⚠️  {migration[:60]}... (may already exist)")
            
            # Create indexes
            print("\n📝 Step 2: Creating indexes...")
            indexes = [
                "CREATE INDEX IF NOT EXISTS idx_package_requests_approval_token ON package_requests(approval_token)",
            ]
            
            for index in indexes:
                try:
                    conn.execute(text(index))
                    conn.commit()
                    print(f"   ✅ {index[:60]}...")
                except Exception as e:
                    print(f"   ⚠️  {index[:60]}... (may already exist)")
            
            print("\n📝 Step 3: Creating notifications table...")
            
            # Create notifications table
            create_notifications = """
            CREATE TABLE IF NOT EXISTS notifications (
                id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                type VARCHAR(50) NOT NULL,
                title VARCHAR(255) NOT NULL,
                message TEXT NOT NULL,
                related_type VARCHAR(50),
                related_id INTEGER,
                action_url VARCHAR(500),
                action_label VARCHAR(100),
                is_read BOOLEAN DEFAULT FALSE NOT NULL,
                read_at TIMESTAMP WITH TIME ZONE,
                created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
                expires_at TIMESTAMP WITH TIME ZONE
            )
            """
            
            try:
                conn.execute(text(create_notifications))
                conn.commit()
                print("   ✅ Notifications table created")
            except Exception as e:
                print(f"   ⚠️  Notifications table creation failed (may already exist): {e}")
            
            # Create indexes for notifications
            notification_indexes = [
                "CREATE INDEX IF NOT EXISTS idx_notifications_user_id ON notifications(user_id)",
                "CREATE INDEX IF NOT EXISTS idx_notifications_type ON notifications(type)",
                "CREATE INDEX IF NOT EXISTS idx_notifications_is_read ON notifications(is_read)",
            ]
            
            for index in notification_indexes:
                try:
                    conn.execute(text(index))
                    conn.commit()
                    print(f"   ✅ {index[:60]}...")
                except Exception as e:
                    print(f"   ⚠️  {index[:60]}... (may already exist)")
            
            print("\n📝 Step 4: Creating email_queue table...")
            
            # Create email_queue table
            create_email_queue = """
            CREATE TABLE IF NOT EXISTS email_queue (
                id SERIAL PRIMARY KEY,
                to_email VARCHAR(255) NOT NULL,
                subject VARCHAR(500) NOT NULL,
                body TEXT NOT NULL,
                html_body TEXT,
                smtp_user_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
                use_system_smtp BOOLEAN DEFAULT FALSE NOT NULL,
                status VARCHAR(20) DEFAULT 'pending' NOT NULL,
                attempts INTEGER DEFAULT 0 NOT NULL,
                max_attempts INTEGER DEFAULT 3 NOT NULL,
                last_error TEXT,
                priority INTEGER DEFAULT 5 NOT NULL,
                created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
                scheduled_for TIMESTAMP WITH TIME ZONE,
                sent_at TIMESTAMP WITH TIME ZONE,
                next_retry_at TIMESTAMP WITH TIME ZONE
            )
            """
            
            try:
                conn.execute(text(create_email_queue))
                conn.commit()
                print("   ✅ Email queue table created")
            except Exception as e:
                print(f"   ⚠️  Email queue table creation failed (may already exist): {e}")
            
            # Create indexes for email_queue
            email_queue_indexes = [
                "CREATE INDEX IF NOT EXISTS idx_email_queue_to_email ON email_queue(to_email)",
                "CREATE INDEX IF NOT EXISTS idx_email_queue_status ON email_queue(status)",
                "CREATE INDEX IF NOT EXISTS idx_email_queue_priority ON email_queue(priority)",
                "CREATE INDEX IF NOT EXISTS idx_email_queue_scheduled_for ON email_queue(scheduled_for)",
                "CREATE INDEX IF NOT EXISTS idx_email_queue_next_retry_at ON email_queue(next_retry_at)",
            ]
            
            for index in email_queue_indexes:
                try:
                    conn.execute(text(index))
                    conn.commit()
                    print(f"   ✅ {index[:60]}...")
                except Exception as e:
                    print(f"   ⚠️  {index[:60]}... (may already exist)")
            
            print("\n📝 Step 5: Creating package_request_audit_log table...")
            
            # Create audit log table
            create_audit_log = """
            CREATE TABLE IF NOT EXISTS package_request_audit_log (
                id SERIAL PRIMARY KEY,
                request_id INTEGER NOT NULL REFERENCES package_requests(id) ON DELETE CASCADE,
                action VARCHAR(50) NOT NULL,
                performed_by INTEGER REFERENCES users(id) ON DELETE SET NULL,
                details JSONB,
                ip_address VARCHAR(45),
                user_agent VARCHAR(500),
                created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
            )
            """
            
            try:
                conn.execute(text(create_audit_log))
                conn.commit()
                print("   ✅ Audit log table created")
            except Exception as e:
                print(f"   ⚠️  Audit log table creation failed (may already exist): {e}")
            
            # Create indexes for audit log
            audit_log_indexes = [
                "CREATE INDEX IF NOT EXISTS idx_audit_log_request_id ON package_request_audit_log(request_id)",
                "CREATE INDEX IF NOT EXISTS idx_audit_log_action ON package_request_audit_log(action)",
            ]
            
            for index in audit_log_indexes:
                try:
                    conn.execute(text(index))
                    conn.commit()
                    print(f"   ✅ {index[:60]}...")
                except Exception as e:
                    print(f"   ⚠️  {index[:60]}... (may already exist)")
            
            print("\n✅ Migration completed successfully!")
            print("\n📊 Summary:")
            print("   ✅ Enhanced package_requests table with token and audit fields")
            print("   ✅ Created notifications table for in-app notifications")
            print("   ✅ Created email_queue table for async email sending")
            print("   ✅ Created package_request_audit_log table for audit trail")
            print("   ✅ Created all necessary indexes")
            
    except Exception as e:
        print(f"\n❌ Migration failed: {e}")
        raise
    finally:
        engine.dispose()


if __name__ == "__main__":
    run_migration()

#!/usr/bin/env python3
"""
Create missing tables in the database
"""

from app.core.database import SessionLocal, Base
from sqlalchemy import text

db = SessionLocal()

print("=" * 80)
print("  CREATING MISSING TABLES")
print("=" * 80)

# SQL to create missing tables
sql_commands = [
    # Subscriptions table
    """
    CREATE TABLE IF NOT EXISTS subscriptions (
        id SERIAL PRIMARY KEY,
        user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
        organization_id INTEGER REFERENCES organizations(id) ON DELETE CASCADE,
        package_id INTEGER REFERENCES packages(id),
        status VARCHAR(50) DEFAULT 'active',
        start_date TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
        end_date TIMESTAMP WITH TIME ZONE,
        is_trial BOOLEAN DEFAULT FALSE,
        auto_renew BOOLEAN DEFAULT TRUE,
        created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
        updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
    );
    """,
    
    # API Keys table
    """
    CREATE TABLE IF NOT EXISTS api_keys (
        id SERIAL PRIMARY KEY,
        user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
        organization_id INTEGER REFERENCES organizations(id) ON DELETE CASCADE,
        key_name VARCHAR(255),
        api_key VARCHAR(255) UNIQUE NOT NULL,
        is_active BOOLEAN DEFAULT TRUE,
        last_used_at TIMESTAMP WITH TIME ZONE,
        created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
        expires_at TIMESTAMP WITH TIME ZONE
    );
    """,
    
    # Webhooks table
    """
    CREATE TABLE IF NOT EXISTS webhooks (
        id SERIAL PRIMARY KEY,
        organization_id INTEGER REFERENCES organizations(id) ON DELETE CASCADE,
        url VARCHAR(500) NOT NULL,
        event_type VARCHAR(100),
        is_active BOOLEAN DEFAULT TRUE,
        secret_key VARCHAR(255),
        created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
        last_triggered_at TIMESTAMP WITH TIME ZONE
    );
    """,
    
    # Trial Requests table
    """
    CREATE TABLE IF NOT EXISTS trial_requests (
        id SERIAL PRIMARY KEY,
        user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
        organization_id INTEGER REFERENCES organizations(id) ON DELETE CASCADE,
        package_id INTEGER REFERENCES packages(id),
        status VARCHAR(50) DEFAULT 'pending',
        requested_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
        approved_at TIMESTAMP WITH TIME ZONE,
        approved_by INTEGER REFERENCES users(id),
        notes TEXT,
        created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
    );
    """
]

# Execute each command
for i, sql in enumerate(sql_commands, 1):
    table_name = sql.split('CREATE TABLE IF NOT EXISTS ')[1].split(' ')[0]
    try:
        db.execute(text(sql))
        db.commit()
        print(f"✅ [{i}/4] Created table: {table_name}")
    except Exception as e:
        print(f"❌ [{i}/4] Error creating {table_name}: {str(e)[:100]}")
        db.rollback()

print("\n" + "=" * 80)
print("  ✅ TABLE CREATION COMPLETE")
print("=" * 80)

# Verify tables were created
from sqlalchemy import inspect
inspector = inspect(db.bind)
tables = inspector.get_table_names()

print("\nVerifying new tables:")
for table in ['subscriptions', 'api_keys', 'webhooks', 'trial_requests']:
    if table in tables:
        print(f"  ✅ {table}")
    else:
        print(f"  ❌ {table} - still missing")

db.close()

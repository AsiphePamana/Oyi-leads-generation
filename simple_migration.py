"""
Simple Migration Script - Creates all tables directly
"""

from sqlalchemy import text
from app.core.database import engine

def create_enums():
    """Create enum types"""
    print("Creating enum types...")
    with engine.connect() as conn:
        try:
            conn.execute(text("""
                CREATE TYPE apiprovider AS ENUM ('apify_google_maps', 'apify_linkedin', 'apify_facebook', 'hunter_io', 'openai')
            """))
            conn.commit()
            print("  ✅ apiprovider enum created")
        except Exception as e:
            if 'already exists' in str(e):
                print("  ⚠️  apiprovider enum already exists")
            else:
                print(f"  ❌ Error: {e}")
        
        try:
            conn.execute(text("""
                CREATE TYPE usagestatus AS ENUM ('normal', 'warning', 'critical', 'exceeded')
            """))
            conn.commit()
            print("  ✅ usagestatus enum created")
        except Exception as e:
            if 'already exists' in str(e):
                print("  ⚠️  usagestatus enum already exists")
            else:
                print(f"  ❌ Error: {e}")

def create_packages_table():
    """Create packages table"""
    print("\nCreating packages table...")
    with engine.connect() as conn:
        try:
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS packages (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR UNIQUE NOT NULL,
                    display_name VARCHAR NOT NULL,
                    description TEXT,
                    price_monthly FLOAT DEFAULT 0.0,
                    price_yearly FLOAT DEFAULT 0.0,
                    is_trial BOOLEAN DEFAULT FALSE,
                    trial_duration_days INTEGER DEFAULT 14,
                    allow_google_maps BOOLEAN DEFAULT FALSE,
                    allow_linkedin BOOLEAN DEFAULT FALSE,
                    allow_facebook BOOLEAN DEFAULT FALSE,
                    lead_generation_limit INTEGER DEFAULT 1000,
                    email_sending_limit INTEGER DEFAULT 1000,
                    team_members_limit INTEGER DEFAULT 1,
                    campaigns_limit INTEGER DEFAULT 5,
                    ai_email_generation BOOLEAN DEFAULT TRUE,
                    ai_response_analysis BOOLEAN DEFAULT TRUE,
                    ai_lead_scoring BOOLEAN DEFAULT TRUE,
                    allow_api_access BOOLEAN DEFAULT FALSE,
                    allow_webhooks BOOLEAN DEFAULT FALSE,
                    allow_custom_integrations BOOLEAN DEFAULT FALSE,
                    priority_support BOOLEAN DEFAULT FALSE,
                    features JSONB,
                    is_active BOOLEAN DEFAULT TRUE,
                    is_default BOOLEAN DEFAULT FALSE,
                    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
                    updated_at TIMESTAMP WITH TIME ZONE
                )
            """))
            conn.commit()
            print("  ✅ packages table created")
        except Exception as e:
            print(f"  ❌ Error: {e}")

def update_organizations_table():
    """Add package fields to organizations"""
    print("\nUpdating organizations table...")
    with engine.connect() as conn:
        fields = [
            ("package_id", "INTEGER REFERENCES packages(id)"),
            ("trial_start_date", "TIMESTAMP WITH TIME ZONE"),
            ("trial_end_date", "TIMESTAMP WITH TIME ZONE"),
            ("is_trial_expired", "BOOLEAN DEFAULT FALSE"),
            ("lead_generation_limit", "INTEGER DEFAULT 1000"),
            ("email_sending_limit", "INTEGER DEFAULT 1000")
        ]
        
        for field_name, field_type in fields:
            try:
                conn.execute(text(f"""
                    ALTER TABLE organizations 
                    ADD COLUMN IF NOT EXISTS {field_name} {field_type}
                """))
                conn.commit()
                print(f"  ✅ Added {field_name}")
            except Exception as e:
                if 'already exists' in str(e):
                    print(f"  ⚠️  {field_name} already exists")
                else:
                    print(f"  ❌ Error adding {field_name}: {e}")

def create_api_usage_tables():
    """Create API usage tables"""
    print("\nCreating API usage tables...")
    with engine.connect() as conn:
        # API Usage Logs
        try:
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS api_usage_logs (
                    id SERIAL PRIMARY KEY,
                    provider apiprovider NOT NULL,
                    endpoint VARCHAR,
                    method VARCHAR,
                    credits_used FLOAT DEFAULT 0.0,
                    requests_count INTEGER DEFAULT 1,
                    success BOOLEAN DEFAULT TRUE,
                    error_message TEXT,
                    response_time_ms INTEGER,
                    organization_id INTEGER,
                    user_id INTEGER,
                    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
                )
            """))
            conn.commit()
            print("  ✅ api_usage_logs table created")
        except Exception as e:
            print(f"  ❌ Error: {e}")
        
        # API Quotas
        try:
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS api_quotas (
                    id SERIAL PRIMARY KEY,
                    provider apiprovider UNIQUE NOT NULL,
                    api_key VARCHAR NOT NULL,
                    monthly_limit FLOAT,
                    daily_limit FLOAT,
                    current_month_usage FLOAT DEFAULT 0.0,
                    current_day_usage FLOAT DEFAULT 0.0,
                    last_reset_date TIMESTAMP WITH TIME ZONE,
                    next_reset_date TIMESTAMP WITH TIME ZONE,
                    status usagestatus DEFAULT 'normal',
                    is_active BOOLEAN DEFAULT TRUE,
                    notify_at_percentage INTEGER DEFAULT 90,
                    last_notification_sent TIMESTAMP WITH TIME ZONE,
                    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
                    updated_at TIMESTAMP WITH TIME ZONE
                )
            """))
            conn.commit()
            print("  ✅ api_quotas table created")
        except Exception as e:
            print(f"  ❌ Error: {e}")
        
        # API Notifications
        try:
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS api_notifications (
                    id SERIAL PRIMARY KEY,
                    provider apiprovider NOT NULL,
                    notification_type VARCHAR NOT NULL,
                    message TEXT NOT NULL,
                    usage_percentage FLOAT NOT NULL,
                    is_read BOOLEAN DEFAULT FALSE,
                    read_at TIMESTAMP WITH TIME ZONE,
                    read_by_user_id INTEGER,
                    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
                )
            """))
            conn.commit()
            print("  ✅ api_notifications table created")
        except Exception as e:
            print(f"  ❌ Error: {e}")

def seed_default_packages():
    """Insert default packages"""
    print("\nSeeding default packages...")
    with engine.connect() as conn:
        try:
            conn.execute(text("""
                INSERT INTO packages (name, display_name, description, price_monthly, price_yearly, is_trial, trial_duration_days, 
                                      allow_google_maps, allow_linkedin, allow_facebook, lead_generation_limit, email_sending_limit, 
                                      team_members_limit, campaigns_limit, ai_email_generation, ai_response_analysis, ai_lead_scoring, is_default)
                VALUES 
                    ('free_trial', 'Free Trial', '14-day free trial with limited features', 0.0, 0.0, TRUE, 14, 
                     FALSE, FALSE, FALSE, 100, 100, 1, 2, TRUE, FALSE, FALSE, TRUE),
                    ('basic', 'Basic', 'Perfect for small businesses', 49.0, 490.0, FALSE, 14, 
                     TRUE, FALSE, FALSE, 1000, 2000, 3, 10, TRUE, TRUE, FALSE, FALSE),
                    ('pro', 'Pro', 'For growing teams', 99.0, 990.0, FALSE, 14, 
                     TRUE, TRUE, FALSE, 5000, 10000, 10, 50, TRUE, TRUE, TRUE, FALSE),
                    ('enterprise', 'Enterprise', 'Unlimited power for large organizations', 299.0, 2990.0, FALSE, 14, 
                     TRUE, TRUE, TRUE, 50000, 100000, 100, 500, TRUE, TRUE, TRUE, FALSE)
                ON CONFLICT (name) DO NOTHING
            """))
            conn.commit()
            print("  ✅ Default packages seeded")
        except Exception as e:
            print(f"  ❌ Error: {e}")

def run_migration():
    print("=" * 60)
    print("🚀 RUNNING SIMPLE MIGRATION")
    print("=" * 60)
    
    create_enums()
    create_packages_table()
    update_organizations_table()
    create_api_usage_tables()
    seed_default_packages()
    
    print("\n" + "=" * 60)
    print("✅ MIGRATION COMPLETED!")
    print("=" * 60)
    print("\nNow run: python test_features.py")

if __name__ == "__main__":
    try:
        run_migration()
    except Exception as e:
        print(f"\n💥 Fatal error: {str(e)}")
        import traceback
        traceback.print_exc()

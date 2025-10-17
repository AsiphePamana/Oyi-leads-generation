-- Manual Migration Script
-- Run this to add all new tables and columns

-- ============================================
-- 1. CREATE PACKAGES TABLE
-- ============================================
CREATE TABLE IF NOT EXISTS packages (
    id SERIAL PRIMARY KEY,
    name VARCHAR UNIQUE NOT NULL,
    display_name VARCHAR NOT NULL,
    description TEXT,
    
    -- Pricing
    price_monthly FLOAT DEFAULT 0.0,
    price_yearly FLOAT DEFAULT 0.0,
    
    -- Trial settings
    is_trial BOOLEAN DEFAULT FALSE,
    trial_duration_days INTEGER DEFAULT 14,
    
    -- Scraping Platform Access
    allow_google_maps BOOLEAN DEFAULT FALSE,
    allow_linkedin BOOLEAN DEFAULT FALSE,
    allow_facebook BOOLEAN DEFAULT FALSE,
    
    -- Quotas
    lead_generation_limit INTEGER DEFAULT 1000,
    email_sending_limit INTEGER DEFAULT 1000,
    team_members_limit INTEGER DEFAULT 1,
    campaigns_limit INTEGER DEFAULT 5,
    
    -- AI Features
    ai_email_generation BOOLEAN DEFAULT TRUE,
    ai_response_analysis BOOLEAN DEFAULT TRUE,
    ai_lead_scoring BOOLEAN DEFAULT TRUE,
    
    -- Advanced Features
    allow_api_access BOOLEAN DEFAULT FALSE,
    allow_webhooks BOOLEAN DEFAULT FALSE,
    allow_custom_integrations BOOLEAN DEFAULT FALSE,
    priority_support BOOLEAN DEFAULT FALSE,
    
    -- Additional features
    features JSONB,
    
    -- Status
    is_active BOOLEAN DEFAULT TRUE,
    is_default BOOLEAN DEFAULT FALSE,
    
    -- Timestamps
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE
);

-- ============================================
-- 2. ADD PACKAGE FIELDS TO ORGANIZATIONS
-- ============================================
ALTER TABLE organizations 
ADD COLUMN IF NOT EXISTS package_id INTEGER REFERENCES packages(id);

ALTER TABLE organizations 
ADD COLUMN IF NOT EXISTS trial_start_date TIMESTAMP WITH TIME ZONE;

ALTER TABLE organizations 
ADD COLUMN IF NOT EXISTS trial_end_date TIMESTAMP WITH TIME ZONE;

ALTER TABLE organizations 
ADD COLUMN IF NOT EXISTS is_trial_expired BOOLEAN DEFAULT FALSE;

ALTER TABLE organizations 
ADD COLUMN IF NOT EXISTS lead_generation_limit INTEGER DEFAULT 1000;

ALTER TABLE organizations 
ADD COLUMN IF NOT EXISTS email_sending_limit INTEGER DEFAULT 1000;

-- ============================================
-- 3. CREATE API USAGE ENUMS
-- ============================================
DO $$ BEGIN
    CREATE TYPE apiprovider AS ENUM ('apify_google_maps', 'apify_linkedin', 'apify_facebook', 'hunter_io', 'openai');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

DO $$ BEGIN
    CREATE TYPE usagestatus AS ENUM ('normal', 'warning', 'critical', 'exceeded');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

-- ============================================
-- 4. CREATE API USAGE TABLES
-- ============================================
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
);

CREATE INDEX IF NOT EXISTS ix_api_usage_logs_provider ON api_usage_logs(provider);
CREATE INDEX IF NOT EXISTS ix_api_usage_logs_created_at ON api_usage_logs(created_at);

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
);

CREATE INDEX IF NOT EXISTS ix_api_quotas_provider ON api_quotas(provider);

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
);

CREATE INDEX IF NOT EXISTS ix_api_notifications_provider ON api_notifications(provider);
CREATE INDEX IF NOT EXISTS ix_api_notifications_created_at ON api_notifications(created_at);

-- ============================================
-- 5. INSERT DEFAULT PACKAGES
-- ============================================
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
ON CONFLICT (name) DO NOTHING;

-- ============================================
-- VERIFICATION QUERIES
-- ============================================
SELECT 'Packages table created' AS status, COUNT(*) AS count FROM packages;
SELECT 'API quotas table created' AS status, COUNT(*) AS count FROM api_quotas;
SELECT 'API usage logs table created' AS status, COUNT(*) AS count FROM api_usage_logs;
SELECT 'API notifications table created' AS status, COUNT(*) AS count FROM api_notifications;

-- Check organizations columns
SELECT column_name 
FROM information_schema.columns 
WHERE table_name = 'organizations' 
AND column_name IN ('package_id', 'trial_start_date', 'trial_end_date', 'is_trial_expired');

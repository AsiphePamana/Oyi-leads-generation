"""Create Business table

Revision ID: f8a3c9d71234
Revises: e5a2b7c98712
Create Date: 2025-12-02 22:35:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = 'f8a3c9d71234'
down_revision = 'e5a2b7c98712'  # This should be the revision of the email_source migration
branch_labels = None
depends_on = None


def upgrade():
    """Create businesses table for storing detailed business information"""
    # Create the businesses table
    op.execute("""
    CREATE TABLE businesses (
        id SERIAL PRIMARY KEY,
        lead_id INTEGER NOT NULL REFERENCES leads(id) ON DELETE CASCADE,
        business_name VARCHAR(255) NOT NULL,
        address TEXT,
        phone VARCHAR(30),
        website VARCHAR(255),
        latitude VARCHAR(20),
        longitude VARCHAR(20),
        city VARCHAR(100),
        state VARCHAR(50),
        country VARCHAR(50),
        postal_code VARCHAR(20),
        category VARCHAR(100),
        description TEXT,
        rating VARCHAR(10),
        review_count INTEGER,
        price_level VARCHAR(10),
        facebook_url VARCHAR(255),
        twitter_url VARCHAR(255),
        instagram_url VARCHAR(255),
        linkedin_url VARCHAR(255),
        source VARCHAR(50),
        source_id VARCHAR(100),
        source_url VARCHAR(500),
        raw_data JSONB,
        is_verified BOOLEAN NOT NULL DEFAULT false,
        created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now(),
        updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now()
    );
    """)
    
    # Add indexes for performance
    op.execute("""
    CREATE INDEX ix_businesses_business_name ON businesses (business_name);
    CREATE INDEX ix_businesses_id ON businesses (id);
    CREATE INDEX ix_businesses_lead_id ON businesses (lead_id);
    """)


def downgrade():
    """Drop businesses table"""
    op.execute("""
    DROP TABLE IF EXISTS businesses CASCADE;
    """)

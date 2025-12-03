"""Add email_source column

Revision ID: e5a2b7c98712
Revises: d4dea0a5ef03
Create Date: 2025-12-02 22:30:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'e5a2b7c98712'
down_revision = 'd4dea0a5ef03'  # Update this to your latest migration
branch_labels = None
depends_on = None


def upgrade():
    """Add email_source column to leads table"""
    # Add the email_source column
    op.execute("""
    ALTER TABLE leads 
    ADD COLUMN email_source VARCHAR(50);
    
    -- Add comment explaining the column
    COMMENT ON COLUMN leads.email_source IS 'Source of the email (website, domain_pattern, directory_mining, social_media, whois_dns, multi_engine_search)';
    
    -- Update existing rows to have 'unknown' as email_source if they have an email
    UPDATE leads SET email_source = 'unknown' WHERE email IS NOT NULL;
    """)


def downgrade():
    """Remove email_source column from leads table"""
    op.execute("""
    ALTER TABLE leads DROP COLUMN IF EXISTS email_source;
    """)

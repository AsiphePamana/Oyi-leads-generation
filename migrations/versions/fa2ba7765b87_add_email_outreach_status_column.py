"""add_email_outreach_status_column

Revision ID: fa2ba7765b87
Revises: 7c3561dfb70d
Create Date: 2025-11-14 22:12:55.988652

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'fa2ba7765b87'
down_revision = '7c3561dfb70d'
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Add email_outreach_status column to leads table"""
    
    op.execute("""
        ALTER TABLE leads 
        ADD COLUMN IF NOT EXISTS email_outreach_status VARCHAR(50) DEFAULT 'new' NOT NULL;
    """)
    
    # Create index for better query performance
    op.execute("""
        CREATE INDEX IF NOT EXISTS ix_leads_email_outreach_status 
        ON leads (email_outreach_status);
    """)


def downgrade() -> None:
    """Remove email_outreach_status column from leads table"""
    
    op.execute("DROP INDEX IF EXISTS ix_leads_email_outreach_status;")
    op.execute("ALTER TABLE leads DROP COLUMN IF EXISTS email_outreach_status;")

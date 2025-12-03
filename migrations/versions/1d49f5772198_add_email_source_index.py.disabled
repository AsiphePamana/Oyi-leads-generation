"""Add index to email_source column

Revision ID: 1d49f5772198
Revises: f8a3c9d71234
Create Date: 2025-12-02 23:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '1d49f5772198'
down_revision = 'f8a3c9d71234'
branch_labels = None
depends_on = None


def upgrade():
    """Add index to email_source column for better query performance"""
    op.execute("""
    CREATE INDEX IF NOT EXISTS ix_leads_email_source ON leads (email_source);
    """)


def downgrade():
    """Remove index from email_source column"""
    op.execute("""
    DROP INDEX IF EXISTS ix_leads_email_source;
    """)

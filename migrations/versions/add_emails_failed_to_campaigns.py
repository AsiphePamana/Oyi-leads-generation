"""Add emails_failed column to campaigns

Revision ID: add_emails_failed
Revises: add_org_columns_002
Create Date: 2025-11-07 20:32:00

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'add_emails_failed'
down_revision = 'add_org_columns_002'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add emails_failed column to campaigns table
    op.add_column('campaigns', sa.Column('emails_failed', sa.Integer(), nullable=True, server_default='0'))


def downgrade() -> None:
    # Remove emails_failed column from campaigns table
    op.drop_column('campaigns', 'emails_failed')

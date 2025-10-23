"""add_quota_columns_to_organizations

Revision ID: 77f3b3da64c8
Revises: e3191a307a47
Create Date: 2025-10-23 11:40:57.224543

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '77f3b3da64c8'
down_revision = 'e3191a307a47'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add quota tracking columns to organizations table
    op.add_column('organizations', sa.Column('email_quota_used', sa.Integer(), nullable=False, server_default='0'))
    op.add_column('organizations', sa.Column('lead_quota_used', sa.Integer(), nullable=False, server_default='0'))
    op.add_column('organizations', sa.Column('ai_quota_used', sa.Integer(), nullable=False, server_default='0'))
    op.add_column('organizations', sa.Column('scraping_quota_used', sa.Integer(), nullable=False, server_default='0'))


def downgrade() -> None:
    # Remove quota tracking columns from organizations table
    op.drop_column('organizations', 'scraping_quota_used')
    op.drop_column('organizations', 'ai_quota_used')
    op.drop_column('organizations', 'lead_quota_used')
    op.drop_column('organizations', 'email_quota_used')

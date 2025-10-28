"""add missing organization columns - trial and limits

Revision ID: add_org_columns_002
Revises: add_user_columns_001
Create Date: 2025-10-28 09:01:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'add_org_columns_002'
down_revision = 'add_user_columns_001'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add missing trial and limit columns to organizations table
    op.add_column('organizations', sa.Column('is_trial_expired', sa.Boolean(), nullable=True, server_default='false'))
    op.add_column('organizations', sa.Column('lead_generation_limit', sa.Integer(), nullable=True, server_default='1000'))
    op.add_column('organizations', sa.Column('email_sending_limit', sa.Integer(), nullable=True, server_default='1000'))


def downgrade() -> None:
    # Drop the columns
    op.drop_column('organizations', 'email_sending_limit')
    op.drop_column('organizations', 'lead_generation_limit')
    op.drop_column('organizations', 'is_trial_expired')

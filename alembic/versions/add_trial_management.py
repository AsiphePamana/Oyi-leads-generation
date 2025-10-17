"""Add trial management

Revision ID: add_trial_management
Revises: add_api_usage_monitoring
Create Date: 2025-10-16

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = 'add_trial_management'
down_revision = 'add_api_usage_monitoring'
branch_labels = None
depends_on = None


def upgrade():
    # Add trial fields to packages table
    op.add_column('packages', sa.Column('is_trial', sa.Boolean(), nullable=True, default=False))
    op.add_column('packages', sa.Column('trial_duration_days', sa.Integer(), nullable=True, default=14))
    
    # Add trial tracking fields to organizations table
    op.add_column('organizations', sa.Column('trial_start_date', sa.DateTime(timezone=True), nullable=True))
    op.add_column('organizations', sa.Column('trial_end_date', sa.DateTime(timezone=True), nullable=True))
    op.add_column('organizations', sa.Column('is_trial_expired', sa.Boolean(), nullable=True, default=False))


def downgrade():
    # Remove trial fields from organizations
    op.drop_column('organizations', 'is_trial_expired')
    op.drop_column('organizations', 'trial_end_date')
    op.drop_column('organizations', 'trial_start_date')
    
    # Remove trial fields from packages
    op.drop_column('packages', 'trial_duration_days')
    op.drop_column('packages', 'is_trial')

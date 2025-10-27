"""add packages table

Revision ID: add_packages_001
Revises: eb565d8dd3e0
Create Date: 2025-10-27 23:30:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = 'add_packages_001'
down_revision = 'eb565d8dd3e0'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create packages table
    op.create_table('packages',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('name', sa.String(), nullable=False),
    sa.Column('display_name', sa.String(), nullable=False),
    sa.Column('description', sa.String(), nullable=True),
    sa.Column('price_monthly', sa.Float(), nullable=True, server_default='0.0'),
    sa.Column('price_yearly', sa.Float(), nullable=True, server_default='0.0'),
    sa.Column('is_trial', sa.Boolean(), nullable=True, server_default='false'),
    sa.Column('trial_duration_days', sa.Integer(), nullable=True, server_default='14'),
    sa.Column('allow_google_maps', sa.Boolean(), nullable=True, server_default='false'),
    sa.Column('allow_linkedin', sa.Boolean(), nullable=True, server_default='false'),
    sa.Column('allow_facebook', sa.Boolean(), nullable=True, server_default='false'),
    sa.Column('lead_generation_limit', sa.Integer(), nullable=True, server_default='1000'),
    sa.Column('email_sending_limit', sa.Integer(), nullable=True, server_default='1000'),
    sa.Column('team_members_limit', sa.Integer(), nullable=True, server_default='1'),
    sa.Column('campaigns_limit', sa.Integer(), nullable=True, server_default='5'),
    sa.Column('ai_email_generation', sa.Boolean(), nullable=True, server_default='true'),
    sa.Column('ai_response_analysis', sa.Boolean(), nullable=True, server_default='true'),
    sa.Column('ai_lead_scoring', sa.Boolean(), nullable=True, server_default='true'),
    sa.Column('allow_api_access', sa.Boolean(), nullable=True, server_default='false'),
    sa.Column('allow_webhooks', sa.Boolean(), nullable=True, server_default='false'),
    sa.Column('allow_custom_integrations', sa.Boolean(), nullable=True, server_default='false'),
    sa.Column('priority_support', sa.Boolean(), nullable=True, server_default='false'),
    sa.Column('dedicated_account_manager', sa.Boolean(), nullable=True, server_default='false'),
    sa.Column('white_label_options', sa.Boolean(), nullable=True, server_default='false'),
    sa.Column('features', sa.JSON(), nullable=True),
    sa.Column('is_active', sa.Boolean(), nullable=True, server_default='true'),
    sa.Column('is_default', sa.Boolean(), nullable=True, server_default='false'),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
    sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('name')
    )
    op.create_index(op.f('ix_packages_id'), 'packages', ['id'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_packages_id'), table_name='packages')
    op.drop_table('packages')

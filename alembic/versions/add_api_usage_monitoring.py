"""Add API usage monitoring

Revision ID: add_api_usage_monitoring
Revises: add_package_system
Create Date: 2025-10-16

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = 'add_api_usage_monitoring'
down_revision = 'add_package_system'
branch_labels = None
depends_on = None


def upgrade():
    # Create API usage logs table
    op.create_table(
        'api_usage_logs',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('provider', sa.Enum('apify_google_maps', 'apify_linkedin', 'apify_facebook', 'hunter_io', 'openai', name='apiprovider'), nullable=False),
        sa.Column('endpoint', sa.String(), nullable=True),
        sa.Column('method', sa.String(), nullable=True),
        sa.Column('credits_used', sa.Float(), nullable=True, default=0.0),
        sa.Column('requests_count', sa.Integer(), nullable=True, default=1),
        sa.Column('success', sa.Boolean(), nullable=True, default=True),
        sa.Column('error_message', sa.Text(), nullable=True),
        sa.Column('response_time_ms', sa.Integer(), nullable=True),
        sa.Column('organization_id', sa.Integer(), nullable=True),
        sa.Column('user_id', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_api_usage_logs_provider', 'api_usage_logs', ['provider'])
    op.create_index('ix_api_usage_logs_created_at', 'api_usage_logs', ['created_at'])

    # Create API quotas table
    op.create_table(
        'api_quotas',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('provider', sa.Enum('apify_google_maps', 'apify_linkedin', 'apify_facebook', 'hunter_io', 'openai', name='apiprovider'), nullable=False),
        sa.Column('api_key', sa.String(), nullable=False),
        sa.Column('monthly_limit', sa.Float(), nullable=True),
        sa.Column('daily_limit', sa.Float(), nullable=True),
        sa.Column('current_month_usage', sa.Float(), nullable=True, default=0.0),
        sa.Column('current_day_usage', sa.Float(), nullable=True, default=0.0),
        sa.Column('last_reset_date', sa.DateTime(timezone=True), nullable=True),
        sa.Column('next_reset_date', sa.DateTime(timezone=True), nullable=True),
        sa.Column('status', sa.Enum('normal', 'warning', 'critical', 'exceeded', name='usagestatus'), nullable=True, default='normal'),
        sa.Column('is_active', sa.Boolean(), nullable=True, default=True),
        sa.Column('notify_at_percentage', sa.Integer(), nullable=True, default=90),
        sa.Column('last_notification_sent', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('provider')
    )
    op.create_index('ix_api_quotas_provider', 'api_quotas', ['provider'])

    # Create API notifications table
    op.create_table(
        'api_notifications',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('provider', sa.Enum('apify_google_maps', 'apify_linkedin', 'apify_facebook', 'hunter_io', 'openai', name='apiprovider'), nullable=False),
        sa.Column('notification_type', sa.String(), nullable=False),
        sa.Column('message', sa.Text(), nullable=False),
        sa.Column('usage_percentage', sa.Float(), nullable=False),
        sa.Column('is_read', sa.Boolean(), nullable=True, default=False),
        sa.Column('read_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('read_by_user_id', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_api_notifications_provider', 'api_notifications', ['provider'])
    op.create_index('ix_api_notifications_created_at', 'api_notifications', ['created_at'])


def downgrade():
    # Drop tables
    op.drop_table('api_notifications')
    op.drop_table('api_quotas')
    op.drop_table('api_usage_logs')
    
    # Drop enums
    op.execute('DROP TYPE IF EXISTS apiprovider')
    op.execute('DROP TYPE IF EXISTS usagestatus')

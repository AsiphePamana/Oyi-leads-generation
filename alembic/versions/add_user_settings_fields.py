"""add user settings fields

Revision ID: add_user_settings_001
Revises: add_package_requests_001
Create Date: 2025-10-16 21:15:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = 'add_user_settings_001'
down_revision = 'add_package_requests_001'
branch_labels = None
depends_on = None


def upgrade():
    # Add SMTP configuration fields
    op.add_column('users', sa.Column('smtp_host', sa.String(255), nullable=True))
    op.add_column('users', sa.Column('smtp_port', sa.Integer(), nullable=True))
    op.add_column('users', sa.Column('smtp_username', sa.String(255), nullable=True))
    op.add_column('users', sa.Column('smtp_password', sa.String(255), nullable=True))
    op.add_column('users', sa.Column('smtp_use_tls', sa.Boolean(), nullable=True, server_default='true'))
    op.add_column('users', sa.Column('smtp_use_ssl', sa.Boolean(), nullable=True, server_default='false'))
    
    # Add email settings fields
    op.add_column('users', sa.Column('email_from_name', sa.String(255), nullable=True))
    op.add_column('users', sa.Column('email_from_address', sa.String(255), nullable=True))
    op.add_column('users', sa.Column('email_signature', sa.Text(), nullable=True))
    
    # Add profile fields
    op.add_column('users', sa.Column('phone', sa.String(50), nullable=True))
    op.add_column('users', sa.Column('timezone', sa.String(50), nullable=True, server_default='UTC'))
    
    # Add notification preferences
    op.add_column('users', sa.Column('email_notifications', sa.Boolean(), nullable=True, server_default='true'))
    op.add_column('users', sa.Column('lead_notifications', sa.Boolean(), nullable=True, server_default='true'))
    op.add_column('users', sa.Column('campaign_notifications', sa.Boolean(), nullable=True, server_default='true'))
    op.add_column('users', sa.Column('response_notifications', sa.Boolean(), nullable=True, server_default='true'))
    op.add_column('users', sa.Column('meeting_notifications', sa.Boolean(), nullable=True, server_default='true'))


def downgrade():
    # Remove notification preferences
    op.drop_column('users', 'meeting_notifications')
    op.drop_column('users', 'response_notifications')
    op.drop_column('users', 'campaign_notifications')
    op.drop_column('users', 'lead_notifications')
    op.drop_column('users', 'email_notifications')
    
    # Remove profile fields
    op.drop_column('users', 'timezone')
    op.drop_column('users', 'phone')
    
    # Remove email settings
    op.drop_column('users', 'email_signature')
    op.drop_column('users', 'email_from_address')
    op.drop_column('users', 'email_from_name')
    
    # Remove SMTP configuration
    op.drop_column('users', 'smtp_use_ssl')
    op.drop_column('users', 'smtp_use_tls')
    op.drop_column('users', 'smtp_password')
    op.drop_column('users', 'smtp_username')
    op.drop_column('users', 'smtp_port')
    op.drop_column('users', 'smtp_host')

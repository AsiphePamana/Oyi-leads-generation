"""add missing user columns - smtp email profile notifications

Revision ID: add_user_columns_001
Revises: add_org_package_001
Create Date: 2025-10-28 08:40:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'add_user_columns_001'
down_revision = 'add_org_package_001'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add SMTP Configuration columns
    op.add_column('users', sa.Column('smtp_host', sa.String(length=255), nullable=True))
    op.add_column('users', sa.Column('smtp_port', sa.Integer(), nullable=True))
    op.add_column('users', sa.Column('smtp_username', sa.String(length=255), nullable=True))
    op.add_column('users', sa.Column('smtp_password', sa.String(length=255), nullable=True))
    op.add_column('users', sa.Column('smtp_use_tls', sa.Boolean(), nullable=True, server_default='true'))
    op.add_column('users', sa.Column('smtp_use_ssl', sa.Boolean(), nullable=True, server_default='false'))
    
    # Add Email Settings columns
    op.add_column('users', sa.Column('email_from_name', sa.String(length=255), nullable=True))
    op.add_column('users', sa.Column('email_from_address', sa.String(length=255), nullable=True))
    op.add_column('users', sa.Column('email_signature', sa.Text(), nullable=True))
    
    # Add Profile Settings columns
    op.add_column('users', sa.Column('phone', sa.String(length=50), nullable=True))
    op.add_column('users', sa.Column('timezone', sa.String(length=50), nullable=True, server_default='UTC'))
    
    # Add Notification Preferences columns
    op.add_column('users', sa.Column('email_notifications', sa.Boolean(), nullable=True, server_default='true'))
    op.add_column('users', sa.Column('lead_notifications', sa.Boolean(), nullable=True, server_default='true'))
    op.add_column('users', sa.Column('campaign_notifications', sa.Boolean(), nullable=True, server_default='true'))
    op.add_column('users', sa.Column('response_notifications', sa.Boolean(), nullable=True, server_default='true'))
    op.add_column('users', sa.Column('meeting_notifications', sa.Boolean(), nullable=True, server_default='true'))


def downgrade() -> None:
    # Drop Notification Preferences columns
    op.drop_column('users', 'meeting_notifications')
    op.drop_column('users', 'response_notifications')
    op.drop_column('users', 'campaign_notifications')
    op.drop_column('users', 'lead_notifications')
    op.drop_column('users', 'email_notifications')
    
    # Drop Profile Settings columns
    op.drop_column('users', 'timezone')
    op.drop_column('users', 'phone')
    
    # Drop Email Settings columns
    op.drop_column('users', 'email_signature')
    op.drop_column('users', 'email_from_address')
    op.drop_column('users', 'email_from_name')
    
    # Drop SMTP Configuration columns
    op.drop_column('users', 'smtp_use_ssl')
    op.drop_column('users', 'smtp_use_tls')
    op.drop_column('users', 'smtp_password')
    op.drop_column('users', 'smtp_username')
    op.drop_column('users', 'smtp_port')
    op.drop_column('users', 'smtp_host')

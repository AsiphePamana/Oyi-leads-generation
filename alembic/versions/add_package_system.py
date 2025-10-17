"""Add package system

Revision ID: add_package_system
Revises: 
Create Date: 2025-10-16

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = 'add_package_system'
down_revision = '1d4b7c2303a8'  # add company_name to users
branch_labels = None
depends_on = None


def upgrade():
    # Create packages table
    op.create_table(
        'packages',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('display_name', sa.String(), nullable=False),
        sa.Column('description', sa.String(), nullable=True),
        sa.Column('price_monthly', sa.Float(), nullable=True, default=0.0),
        sa.Column('price_yearly', sa.Float(), nullable=True, default=0.0),
        
        # Scraping Platform Access
        sa.Column('allow_google_maps', sa.Boolean(), nullable=True, default=False),
        sa.Column('allow_linkedin', sa.Boolean(), nullable=True, default=False),
        sa.Column('allow_facebook', sa.Boolean(), nullable=True, default=False),
        
        # Quotas
        sa.Column('lead_generation_limit', sa.Integer(), nullable=True, default=1000),
        sa.Column('email_sending_limit', sa.Integer(), nullable=True, default=1000),
        sa.Column('team_members_limit', sa.Integer(), nullable=True, default=1),
        sa.Column('campaigns_limit', sa.Integer(), nullable=True, default=5),
        
        # AI Features
        sa.Column('ai_email_generation', sa.Boolean(), nullable=True, default=True),
        sa.Column('ai_response_analysis', sa.Boolean(), nullable=True, default=True),
        sa.Column('ai_lead_scoring', sa.Boolean(), nullable=True, default=True),
        
        # Advanced Features
        sa.Column('allow_api_access', sa.Boolean(), nullable=True, default=False),
        sa.Column('allow_webhooks', sa.Boolean(), nullable=True, default=False),
        sa.Column('allow_custom_integrations', sa.Boolean(), nullable=True, default=False),
        sa.Column('priority_support', sa.Boolean(), nullable=True, default=False),
        
        # Additional features
        sa.Column('features', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        
        # Status
        sa.Column('is_active', sa.Boolean(), nullable=True, default=True),
        sa.Column('is_default', sa.Boolean(), nullable=True, default=False),
        
        # Timestamps
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
        
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('name')
    )
    
    # Add package_id to organizations table
    op.add_column('organizations', sa.Column('package_id', sa.Integer(), nullable=True))
    op.create_foreign_key('fk_organizations_package', 'organizations', 'packages', ['package_id'], ['id'])
    
    # Add legacy quota columns if they don't exist
    # These will be overridden by package settings
    try:
        op.add_column('organizations', sa.Column('lead_generation_limit', sa.Integer(), nullable=True, default=1000))
    except:
        pass  # Column might already exist
    
    try:
        op.add_column('organizations', sa.Column('email_sending_limit', sa.Integer(), nullable=True, default=1000))
    except:
        pass  # Column might already exist


def downgrade():
    # Remove foreign key and column from organizations
    op.drop_constraint('fk_organizations_package', 'organizations', type_='foreignkey')
    op.drop_column('organizations', 'package_id')
    
    # Drop packages table
    op.drop_table('packages')

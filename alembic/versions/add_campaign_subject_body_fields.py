"""add campaign subject and body fields

Revision ID: add_campaign_subject_body
Revises: add_user_settings_fields
Create Date: 2025-10-19 19:55:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'add_campaign_subject_body'
down_revision = 'add_user_settings_fields'
branch_labels = None
depends_on = None


def upgrade():
    # Make email_template_id nullable
    op.alter_column('campaigns', 'email_template_id',
                    existing_type=sa.Integer(),
                    nullable=True)
    
    # Add subject and body columns
    op.add_column('campaigns', sa.Column('subject', sa.String(length=500), nullable=True))
    op.add_column('campaigns', sa.Column('body', sa.Text(), nullable=True))


def downgrade():
    # Remove subject and body columns
    op.drop_column('campaigns', 'body')
    op.drop_column('campaigns', 'subject')
    
    # Make email_template_id non-nullable again
    op.alter_column('campaigns', 'email_template_id',
                    existing_type=sa.Integer(),
                    nullable=False)

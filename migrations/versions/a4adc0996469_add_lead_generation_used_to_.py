"""add_lead_generation_used_to_organizations

Revision ID: a4adc0996469
Revises: add_emails_failed
Create Date: 2025-11-07 21:53:34.251472

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'a4adc0996469'
down_revision = 'add_emails_failed'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add lead_generation_used column to organizations table
    op.add_column('organizations', sa.Column('lead_generation_used', sa.Integer(), nullable=False, server_default='0'))


def downgrade() -> None:
    # Remove lead_generation_used column from organizations table
    op.drop_column('organizations', 'lead_generation_used')

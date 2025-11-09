"""add_attachments_to_email_templates

Revision ID: ef7bc326937f
Revises: a4adc0996469
Create Date: 2025-11-09 18:38:50.275163

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = 'ef7bc326937f'
down_revision = 'a4adc0996469'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add attachments column as JSON (JSONB in PostgreSQL for better performance)
    op.add_column('email_templates', sa.Column('attachments', sa.JSON(), nullable=True))


def downgrade() -> None:
    # Remove attachments column
    op.drop_column('email_templates', 'attachments')

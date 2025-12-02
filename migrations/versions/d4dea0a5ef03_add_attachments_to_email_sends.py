"""add_attachments_to_email_sends

Revision ID: d4dea0a5ef03
Revises: fa2ba7765b87
Create Date: 2025-12-02 17:52:06.014923

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision = 'd4dea0a5ef03'
down_revision = 'fa2ba7765b87'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add attachments column as JSON (JSONB in PostgreSQL for better performance)
    op.add_column('email_sends', sa.Column('attachments', sa.JSON(), nullable=True))


def downgrade() -> None:
    # Remove attachments column
    op.drop_column('email_sends', 'attachments')

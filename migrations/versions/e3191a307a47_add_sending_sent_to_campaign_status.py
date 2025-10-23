"""add_sending_sent_to_campaign_status

Revision ID: e3191a307a47
Revises: f753eab39c1a
Create Date: 2025-10-22 16:45:51.196868

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'e3191a307a47'
down_revision = 'f753eab39c1a'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Recreate campaignstatus enum with new values
    op.execute("DROP TYPE IF EXISTS campaignstatus CASCADE")
    op.execute("""
        CREATE TYPE campaignstatus AS ENUM (
            'draft', 
            'scheduled', 
            'sending', 
            'running', 
            'sent', 
            'paused', 
            'completed', 
            'cancelled'
        )
    """)


def downgrade() -> None:
    # Note: PostgreSQL doesn't support removing enum values
    # You would need to recreate the enum to remove values
    pass

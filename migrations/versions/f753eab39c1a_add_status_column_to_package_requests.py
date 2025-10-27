"""add_status_column_to_package_requests

Revision ID: f753eab39c1a
Revises: 85befa4291c0
Create Date: 2025-10-22 16:11:01.975175

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'f753eab39c1a'
down_revision = '85befa4291c0'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Skip: package_requests table doesn't exist (was never created)
    # op.execute("""
    #     ALTER TABLE package_requests 
    #     ADD COLUMN IF NOT EXISTS status requeststatus DEFAULT 'pending' NOT NULL
    # """)
    pass


def downgrade() -> None:
    # Skip: package_requests table doesn't exist
    # op.drop_column('package_requests', 'status')
    pass

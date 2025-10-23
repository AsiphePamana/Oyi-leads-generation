"""fix_requeststatus_enum

Revision ID: 85befa4291c0
Revises: 69865ce96c65
Create Date: 2025-10-22 16:00:38.835088

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '85befa4291c0'
down_revision = '69865ce96c65'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Drop and recreate the requeststatus enum with correct values
    op.execute("DROP TYPE IF EXISTS requeststatus CASCADE")
    op.execute("CREATE TYPE requeststatus AS ENUM ('pending', 'approved', 'rejected')")


def downgrade() -> None:
    # Revert if needed
    pass

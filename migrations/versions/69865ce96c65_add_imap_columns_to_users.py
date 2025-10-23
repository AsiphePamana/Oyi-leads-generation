"""add_imap_columns_to_users

Revision ID: 69865ce96c65
Revises: 871e780200a9
Create Date: 2025-10-22 09:10:52.058959

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '69865ce96c65'
down_revision = '871e780200a9'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add IMAP configuration columns to users table
    op.add_column('users', sa.Column('imap_host', sa.String(255), nullable=True))
    op.add_column('users', sa.Column('imap_port', sa.Integer(), nullable=True))
    op.add_column('users', sa.Column('imap_username', sa.String(255), nullable=True))
    op.add_column('users', sa.Column('imap_password', sa.String(255), nullable=True))
    op.add_column('users', sa.Column('imap_use_ssl', sa.Boolean(), nullable=True))


def downgrade() -> None:
    # Remove IMAP configuration columns from users table
    op.drop_column('users', 'imap_use_ssl')
    op.drop_column('users', 'imap_password')
    op.drop_column('users', 'imap_username')
    op.drop_column('users', 'imap_port')
    op.drop_column('users', 'imap_host')

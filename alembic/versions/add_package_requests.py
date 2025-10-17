"""add package requests table

Revision ID: add_package_requests_001
Revises: 1d4b7c2303a8
Create Date: 2025-10-16 20:50:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = 'add_package_requests_001'
down_revision = '1d4b7c2303a8'
branch_labels = None
depends_on = None


def upgrade():
    # Create enum type for request status
    request_status = postgresql.ENUM('pending', 'approved', 'rejected', name='requeststatus', create_type=True)
    request_status.create(op.get_bind(), checkfirst=True)
    
    # Create package_requests table
    op.create_table(
        'package_requests',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('package_id', sa.Integer(), nullable=False),
        sa.Column('status', request_status, nullable=False, server_default='pending'),
        sa.Column('requested_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('reviewed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('reviewed_by', sa.Integer(), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['package_id'], ['packages.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['reviewed_by'], ['users.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create indexes
    op.create_index('ix_package_requests_id', 'package_requests', ['id'])
    op.create_index('ix_package_requests_user_id', 'package_requests', ['user_id'])
    op.create_index('ix_package_requests_package_id', 'package_requests', ['package_id'])
    op.create_index('ix_package_requests_status', 'package_requests', ['status'])
    
    # Create unique constraint to prevent duplicate pending/approved requests
    op.create_index(
        'ix_package_requests_user_package_unique',
        'package_requests',
        ['user_id', 'package_id', 'status'],
        unique=False
    )


def downgrade():
    # Drop indexes
    op.drop_index('ix_package_requests_user_package_unique', 'package_requests')
    op.drop_index('ix_package_requests_status', 'package_requests')
    op.drop_index('ix_package_requests_package_id', 'package_requests')
    op.drop_index('ix_package_requests_user_id', 'package_requests')
    op.drop_index('ix_package_requests_id', 'package_requests')
    
    # Drop table
    op.drop_table('package_requests')
    
    # Drop enum type
    sa.Enum(name='requeststatus').drop(op.get_bind(), checkfirst=True)

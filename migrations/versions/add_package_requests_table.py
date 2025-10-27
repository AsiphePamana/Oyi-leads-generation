"""add package_requests table

Revision ID: add_package_requests_001
Revises: add_packages_001
Create Date: 2025-10-27 23:31:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = 'add_package_requests_001'
down_revision = 'add_packages_001'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Skip: RequestStatus enum already created in migration 85befa4291c0
    # op.execute("CREATE TYPE requeststatus AS ENUM ('pending', 'approved', 'rejected')")
    
    # Create package_requests table
    op.create_table('package_requests',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('user_id', sa.Integer(), nullable=False),
    sa.Column('package_id', sa.Integer(), nullable=False),
    sa.Column('status', postgresql.ENUM('pending', 'approved', 'rejected', name='requeststatus', create_type=False), nullable=False, server_default='pending'),
    sa.Column('requested_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('reviewed_at', sa.DateTime(timezone=True), nullable=True),
    sa.Column('reviewed_by', sa.Integer(), nullable=True),
    sa.Column('approval_token', sa.String(length=255), nullable=True),
    sa.Column('token_expires_at', sa.DateTime(timezone=True), nullable=True),
    sa.Column('request_ip', sa.String(length=45), nullable=True),
    sa.Column('request_user_agent', sa.String(length=500), nullable=True),
    sa.Column('approved_ip', sa.String(length=45), nullable=True),
    sa.Column('approved_user_agent', sa.String(length=500), nullable=True),
    sa.Column('approver_smtp_used', sa.String(length=255), nullable=True),
    sa.Column('rejection_reason', sa.Text(), nullable=True),
    sa.Column('user_notified_at', sa.DateTime(timezone=True), nullable=True),
    sa.Column('admins_notified_at', sa.DateTime(timezone=True), nullable=True),
    sa.ForeignKeyConstraint(['package_id'], ['packages.id'], ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['reviewed_by'], ['users.id'], ondelete='SET NULL'),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_package_requests_approval_token'), 'package_requests', ['approval_token'], unique=True)
    op.create_index(op.f('ix_package_requests_package_id'), 'package_requests', ['package_id'], unique=False)
    op.create_index(op.f('ix_package_requests_status'), 'package_requests', ['status'], unique=False)
    op.create_index(op.f('ix_package_requests_user_id'), 'package_requests', ['user_id'], unique=False)
    
    # Create package_request_audit_log table
    op.create_table('package_request_audit_log',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('request_id', sa.Integer(), nullable=False),
    sa.Column('action', sa.String(length=50), nullable=False),
    sa.Column('performed_by', sa.Integer(), nullable=True),
    sa.Column('details', sa.JSON(), nullable=True),
    sa.Column('ip_address', sa.String(length=45), nullable=True),
    sa.Column('user_agent', sa.String(length=500), nullable=True),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.ForeignKeyConstraint(['performed_by'], ['users.id'], ),
    sa.ForeignKeyConstraint(['request_id'], ['package_requests.id'], ),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_package_request_audit_log_action'), 'package_request_audit_log', ['action'], unique=False)
    op.create_index(op.f('ix_package_request_audit_log_id'), 'package_request_audit_log', ['id'], unique=False)
    op.create_index(op.f('ix_package_request_audit_log_request_id'), 'package_request_audit_log', ['request_id'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_package_request_audit_log_request_id'), table_name='package_request_audit_log')
    op.drop_index(op.f('ix_package_request_audit_log_id'), table_name='package_request_audit_log')
    op.drop_index(op.f('ix_package_request_audit_log_action'), table_name='package_request_audit_log')
    op.drop_table('package_request_audit_log')
    op.drop_index(op.f('ix_package_requests_user_id'), table_name='package_requests')
    op.drop_index(op.f('ix_package_requests_status'), table_name='package_requests')
    op.drop_index(op.f('ix_package_requests_package_id'), table_name='package_requests')
    op.drop_index(op.f('ix_package_requests_approval_token'), table_name='package_requests')
    op.drop_table('package_requests')
    # Skip: RequestStatus enum managed by migration 85befa4291c0 (don't drop it here)
    # op.execute("DROP TYPE requeststatus")

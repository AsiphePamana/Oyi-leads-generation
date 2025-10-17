"""fix invitations table

Revision ID: fix_invitations_001
Revises: add_trial_management
Create Date: 2025-10-16 12:47:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = 'fix_invitations_001'
down_revision = 'add_trial_management'
branch_labels = None
depends_on = None


def upgrade():
    # Check if invitations table exists, if not create it
    conn = op.get_bind()
    inspector = sa.inspect(conn)
    
    # Create enum types if they don't exist
    conn.execute(sa.text("""
        DO $$ BEGIN
            CREATE TYPE invitationtype AS ENUM ('organization', 'team', 'super_admin');
        EXCEPTION
            WHEN duplicate_object THEN null;
        END $$;
    """))
    
    conn.execute(sa.text("""
        DO $$ BEGIN
            CREATE TYPE invitationstatus AS ENUM ('pending', 'accepted', 'declined', 'expired', 'cancelled');
        EXCEPTION
            WHEN duplicate_object THEN null;
        END $$;
    """))
    
    if 'invitations' not in inspector.get_table_names():
        op.create_table(
            'invitations',
            sa.Column('id', sa.Integer(), nullable=False),
            sa.Column('token', sa.String(length=255), nullable=False),
            sa.Column('email', sa.String(length=255), nullable=False),
            sa.Column('invitation_type', sa.Enum('organization', 'team', 'super_admin', name='invitationtype', create_type=False), nullable=False),
            sa.Column('status', sa.Enum('pending', 'accepted', 'declined', 'expired', 'cancelled', name='invitationstatus', create_type=False), nullable=False),
            sa.Column('invited_by_id', sa.Integer(), nullable=False),
            sa.Column('organization_id', sa.Integer(), nullable=True),
            sa.Column('team_id', sa.Integer(), nullable=True),
            sa.Column('organization_role', sa.String(length=50), nullable=True),
            sa.Column('team_role', sa.String(length=50), nullable=True),
            sa.Column('message', sa.Text(), nullable=True),
            sa.Column('extra_data', sa.JSON(), nullable=True),
            sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
            sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
            sa.Column('accepted_at', sa.DateTime(timezone=True), nullable=True),
            sa.PrimaryKeyConstraint('id')
        )
        op.create_index(op.f('ix_invitations_email'), 'invitations', ['email'], unique=False)
        op.create_index(op.f('ix_invitations_id'), 'invitations', ['id'], unique=False)
        op.create_index(op.f('ix_invitations_token'), 'invitations', ['token'], unique=True)
        op.create_foreign_key('invitations_invited_by_id_fkey', 'invitations', 'users', ['invited_by_id'], ['id'])
        op.create_foreign_key('invitations_organization_id_fkey', 'invitations', 'organizations', ['organization_id'], ['id'])
        op.create_foreign_key('invitations_team_id_fkey', 'invitations', 'teams', ['team_id'], ['id'])
    else:
        # Table exists, check if extra_data column exists
        columns = [col['name'] for col in inspector.get_columns('invitations')]
        
        if 'extra_data' not in columns:
            op.add_column('invitations', sa.Column('extra_data', sa.JSON(), nullable=True))


def downgrade():
    # Only drop if we created it
    conn = op.get_bind()
    inspector = sa.inspect(conn)
    
    if 'invitations' in inspector.get_table_names():
        columns = [col['name'] for col in inspector.get_columns('invitations')]
        if 'extra_data' in columns:
            op.drop_column('invitations', 'extra_data')

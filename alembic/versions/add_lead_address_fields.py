"""add lead address fields

Revision ID: add_lead_address_001
Revises: fix_invitations_table
Create Date: 2025-11-14 16:20:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'add_lead_address_001'
down_revision = 'fix_invitations_table'
branch_labels = None
depends_on = None


def upgrade():
    """Add address, city, and industry columns to leads table"""
    
    # Add address column
    op.execute("""
        ALTER TABLE leads 
        ADD COLUMN IF NOT EXISTS address TEXT;
    """)
    
    # Add city column
    op.execute("""
        ALTER TABLE leads 
        ADD COLUMN IF NOT EXISTS city VARCHAR(100);
    """)
    
    # Add industry column
    op.execute("""
        ALTER TABLE leads 
        ADD COLUMN IF NOT EXISTS industry VARCHAR(200);
    """)


def downgrade():
    """Remove address, city, and industry columns from leads table"""
    
    op.drop_column('leads', 'industry')
    op.drop_column('leads', 'city')
    op.drop_column('leads', 'address')

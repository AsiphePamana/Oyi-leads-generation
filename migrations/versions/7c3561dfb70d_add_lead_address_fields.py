"""add_lead_address_fields

Revision ID: 7c3561dfb70d
Revises: 0e1eadaef63b
Create Date: 2025-11-14 16:37:34.494188

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '7c3561dfb70d'
down_revision = '0e1eadaef63b'
branch_labels = None
depends_on = None


def upgrade() -> None:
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


def downgrade() -> None:
    """Remove address, city, and industry columns from leads table"""
    
    op.drop_column('leads', 'industry')
    op.drop_column('leads', 'city')
    op.drop_column('leads', 'address')

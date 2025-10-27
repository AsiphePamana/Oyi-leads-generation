"""add organization package link

Revision ID: add_org_package_001
Revises: add_package_requests_001
Create Date: 2025-10-27 23:32:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = 'add_org_package_001'
down_revision = 'add_package_requests_001'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add package_id column to organizations (if not exists)
    op.execute("""
        DO $$ 
        BEGIN 
            IF NOT EXISTS (
                SELECT 1 FROM information_schema.columns 
                WHERE table_name='organizations' AND column_name='package_id'
            ) THEN
                ALTER TABLE organizations ADD COLUMN package_id INTEGER;
            END IF;
        END $$;
    """)
    
    # Add trial date columns (if not exist)
    op.execute("""
        DO $$ 
        BEGIN 
            IF NOT EXISTS (
                SELECT 1 FROM information_schema.columns 
                WHERE table_name='organizations' AND column_name='trial_start_date'
            ) THEN
                ALTER TABLE organizations ADD COLUMN trial_start_date TIMESTAMP WITH TIME ZONE;
            END IF;
        END $$;
    """)
    
    op.execute("""
        DO $$ 
        BEGIN 
            IF NOT EXISTS (
                SELECT 1 FROM information_schema.columns 
                WHERE table_name='organizations' AND column_name='trial_end_date'
            ) THEN
                ALTER TABLE organizations ADD COLUMN trial_end_date TIMESTAMP WITH TIME ZONE;
            END IF;
        END $$;
    """)
    
    # Add foreign key constraint (will only succeed if column exists and not already constrained)
    op.execute("""
        DO $$ 
        BEGIN 
            IF NOT EXISTS (
                SELECT 1 FROM information_schema.table_constraints 
                WHERE constraint_name='organizations_package_id_fkey' 
                AND table_name='organizations'
            ) THEN
                ALTER TABLE organizations 
                ADD CONSTRAINT organizations_package_id_fkey 
                FOREIGN KEY (package_id) REFERENCES packages(id);
            END IF;
        END $$;
    """)


def downgrade() -> None:
    # Drop foreign key
    op.execute("""
        ALTER TABLE organizations 
        DROP CONSTRAINT IF EXISTS organizations_package_id_fkey
    """)
    # Note: We don't drop the columns in downgrade to avoid data loss
    # op.drop_column('organizations', 'trial_end_date')
    # op.drop_column('organizations', 'trial_start_date')
    # op.drop_column('organizations', 'package_id')

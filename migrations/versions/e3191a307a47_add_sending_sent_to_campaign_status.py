"""add_sending_sent_to_campaign_status

Revision ID: e3191a307a47
Revises: f753eab39c1a
Create Date: 2025-10-22 16:45:51.196868

This migration originally ran ``DROP TYPE ... CASCADE`` to widen the enum.
Postgres cascades a type drop into every column built on that type, so it
silently deleted ``campaigns.status`` and never added it back, leaving every
query against the table failing with UndefinedColumn. It now converts the
column in place instead. Databases already damaged by the original version are
repaired by a1f4c8e37b52.

"""
import re

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'e3191a307a47'
down_revision = 'f753eab39c1a'
branch_labels = None
depends_on = None


STATUS_VALUES = (
    'draft',
    'scheduled',
    'sending',
    'running',
    'sent',
    'paused',
    'completed',
    'cancelled',
)


def upgrade() -> None:
    bind = op.get_bind()
    values = ', '.join("'%s'" % value for value in STATUS_VALUES)

    existing = bind.execute(
        sa.text(
            "SELECT e.enumlabel FROM pg_enum e "
            "JOIN pg_type t ON t.oid = e.enumtypid "
            "WHERE t.typname = 'campaignstatus'"
        )
    ).fetchall()

    if not existing:
        op.execute("CREATE TYPE campaignstatus AS ENUM (%s)" % values)
        return

    if {row[0] for row in existing}.issuperset(STATUS_VALUES):
        return

    # Build the wider type alongside the old one and move every dependent
    # column across, preserving the data. The earlier revision spelled the
    # labels in upper case, so fold them on the way through.
    op.execute("CREATE TYPE campaignstatus_new AS ENUM (%s)" % values)

    dependents = bind.execute(
        sa.text(
            "SELECT c.relname, a.attname, pg_get_expr(d.adbin, d.adrelid) "
            "FROM pg_attribute a "
            "JOIN pg_class c ON c.oid = a.attrelid "
            "JOIN pg_type t ON t.oid = a.atttypid "
            "LEFT JOIN pg_attrdef d ON d.adrelid = a.attrelid AND d.adnum = a.attnum "
            "WHERE t.typname = 'campaignstatus' AND c.relkind = 'r' "
            "AND a.attnum > 0 AND NOT a.attisdropped"
        )
    ).fetchall()

    for table, column, default in dependents:
        op.execute('ALTER TABLE %s ALTER COLUMN %s DROP DEFAULT' % (table, column))
        op.execute(
            'ALTER TABLE %s ALTER COLUMN %s TYPE campaignstatus_new '
            'USING lower(%s::text)::campaignstatus_new' % (table, column, column)
        )
        if default:
            restored = re.sub(r"'([^']*)'", lambda m: "'%s'" % m.group(1).lower(), default)
            restored = restored.replace('campaignstatus', 'campaignstatus_new')
            op.execute(
                'ALTER TABLE %s ALTER COLUMN %s SET DEFAULT %s' % (table, column, restored)
            )

    op.execute('DROP TYPE campaignstatus')
    op.execute('ALTER TYPE campaignstatus_new RENAME TO campaignstatus')


def downgrade() -> None:
    # PostgreSQL cannot remove enum values in place, and narrowing the type
    # would fail against any row already using the wider values.
    pass

"""repair campaigns schema drift

Restores the columns the campaigns table lost or never received:

* ``status`` was destroyed by e3191a307a47, which ran ``DROP TYPE ... CASCADE``.
  Postgres cascades a type drop into every column built on that type, so the
  column went with it and the migration never added it back.
* ``subject`` and ``body`` exist on the model but no migration ever created them.
* ``email_template_id`` is NOT NULL in the schema but nullable on the model,
  which blocks campaigns that carry their content inline instead of via a
  template.

Every step is guarded, so this is safe to run against a database that is
already correct.

Revision ID: a1f4c8e37b52
Revises: d4dea0a5ef03
Create Date: 2026-08-17

"""
import re

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'a1f4c8e37b52'
down_revision = 'd4dea0a5ef03'
branch_labels = None
depends_on = None


# The union of every status used by the model, the workers and the frontend.
CAMPAIGN_STATUS_VALUES = (
    'draft',
    'scheduled',
    'sending',
    'running',
    'sent',
    'paused',
    'completed',
    'cancelled',
    'failed',
)


def _enum_labels(bind, type_name):
    """Return the labels of an existing enum type, or None if it is absent."""
    rows = bind.execute(
        sa.text(
            "SELECT e.enumlabel FROM pg_enum e "
            "JOIN pg_type t ON t.oid = e.enumtypid "
            "WHERE t.typname = :name"
        ),
        {"name": type_name},
    ).fetchall()
    return {row[0] for row in rows} or None


def _dependent_columns(bind, type_name):
    """Every table column declared with the given type, plus its default."""
    return bind.execute(
        sa.text(
            "SELECT c.relname, a.attname, pg_get_expr(d.adbin, d.adrelid) "
            "FROM pg_attribute a "
            "JOIN pg_class c ON c.oid = a.attrelid "
            "JOIN pg_type t ON t.oid = a.atttypid "
            "LEFT JOIN pg_attrdef d ON d.adrelid = a.attrelid AND d.adnum = a.attnum "
            "WHERE t.typname = :name AND c.relkind = 'r' "
            "AND a.attnum > 0 AND NOT a.attisdropped"
        ),
        {"name": type_name},
    ).fetchall()


def rebuild_status_enum(bind):
    """Bring campaignstatus up to the full value set without dropping columns.

    Builds the replacement type alongside the old one and moves each dependent
    column across, which is what e3191a307a47 should have done. Never CASCADE.
    """
    existing = _enum_labels(bind, 'campaignstatus')
    values = ', '.join("'%s'" % value for value in CAMPAIGN_STATUS_VALUES)

    if existing is None:
        op.execute("CREATE TYPE campaignstatus AS ENUM (%s)" % values)
        return

    if existing.issuperset(CAMPAIGN_STATUS_VALUES):
        return

    op.execute("CREATE TYPE campaignstatus_new AS ENUM (%s)" % values)

    for table, column, default in _dependent_columns(bind, 'campaignstatus'):
        # A default still typed as the old enum blocks the column rewrite.
        op.execute('ALTER TABLE %s ALTER COLUMN %s DROP DEFAULT' % (table, column))
        op.execute(
            'ALTER TABLE %s ALTER COLUMN %s TYPE campaignstatus_new '
            'USING lower(%s::text)::campaignstatus_new' % (table, column, column)
        )
        if default:
            # Legacy rows spelled the labels in upper case ('DRAFT'::campaignstatus).
            restored = re.sub(r"'([^']*)'", lambda m: "'%s'" % m.group(1).lower(), default)
            restored = restored.replace('campaignstatus', 'campaignstatus_new')
            op.execute(
                'ALTER TABLE %s ALTER COLUMN %s SET DEFAULT %s' % (table, column, restored)
            )

    op.execute('DROP TYPE campaignstatus')
    op.execute('ALTER TYPE campaignstatus_new RENAME TO campaignstatus')


def upgrade() -> None:
    bind = op.get_bind()
    columns = {column['name'] for column in sa.inspect(bind).get_columns('campaigns')}

    rebuild_status_enum(bind)

    if 'status' not in columns:
        op.execute(
            "ALTER TABLE campaigns ADD COLUMN status campaignstatus "
            "NOT NULL DEFAULT 'draft'"
        )
        # The original values are gone for good, so infer what the timestamps
        # imply. Anything ambiguous stays 'draft': nothing restored here starts
        # sending on its own once a worker is back online.
        op.execute(
            "UPDATE campaigns SET status = 'completed' WHERE completed_at IS NOT NULL"
        )
        op.execute(
            "UPDATE campaigns SET status = 'paused' "
            "WHERE completed_at IS NULL AND started_at IS NOT NULL"
        )

    if 'subject' not in columns:
        op.add_column('campaigns', sa.Column('subject', sa.String(length=500), nullable=True))

    if 'body' not in columns:
        op.add_column('campaigns', sa.Column('body', sa.Text(), nullable=True))

    if 'emails_failed' not in columns:
        op.add_column(
            'campaigns',
            sa.Column('emails_failed', sa.Integer(), nullable=True, server_default='0'),
        )

    if 'email_template_id' in columns:
        # Campaigns may supply subject/body directly instead of a template.
        op.execute('ALTER TABLE campaigns ALTER COLUMN email_template_id DROP NOT NULL')


def downgrade() -> None:
    # Deliberately partial. The pre-repair state had no status column at all,
    # and a downgrade has no business recreating that breakage.
    bind = op.get_bind()
    columns = {column['name'] for column in sa.inspect(bind).get_columns('campaigns')}

    for column in ('body', 'subject'):
        if column in columns:
            op.drop_column('campaigns', column)

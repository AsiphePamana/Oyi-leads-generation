#!/bin/bash
set -e

echo " Starting OYI Backend..."

# SQLAlchemy 1.4 dropped the bare "postgres" dialect name; some hosts
# (e.g. Coolify's managed Postgres) still hand out postgres:// URLs.
if [[ "$DATABASE_URL" == postgres://* ]]; then
    export DATABASE_URL="postgresql://${DATABASE_URL#postgres://}"
fi

# Fix alembic version if needed (one-time fix for removed migrations)
echo " Fixing database version if needed..."
python fix_db_version.py || echo "⚠️  Version fix script failed, trying migrations anyway..."

# Run database migrations
echo " Running database migrations..."
alembic upgrade head

echo " Migrations complete!"

# Start the application - single worker to keep boot time inside the
# platform healthcheck window; bump once the plan has more RAM/CPU headroom.
echo " Starting Uvicorn server..."
echo " Workers: 1"
echo " Concurrency: 1000 (high performance)"
echo " Port: ${PORT:-8000}"

exec uvicorn app.main:app \
    --host 0.0.0.0 \
    --port ${PORT:-8000} \
    --workers 1 \
    --timeout-keep-alive 75 \
    --limit-concurrency 1000 \
    --access-log \
    --log-level info

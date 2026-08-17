#!/bin/bash
set -e

# One image, three roles. Set PROCESS_TYPE on each deployment:
#   web    (default) - the FastAPI API, and the only role that runs migrations
#   worker            - Celery worker; without one, queued email never sends
#   beat              - Celery scheduler; without one, scheduled campaigns and
#                       follow-ups never fire
PROCESS_TYPE="${PROCESS_TYPE:-web}"

# SQLAlchemy 1.4 dropped the bare "postgres" dialect name; some hosts
# (e.g. Coolify's managed Postgres) still hand out postgres:// URLs.
if [[ "$DATABASE_URL" == postgres://* ]]; then
    export DATABASE_URL="postgresql://${DATABASE_URL#postgres://}"
fi

# Queues the worker consumes. These must match the routes in
# app/workers/celery_app.py -- a task routed to a queue nobody consumes is
# accepted by the broker and then sits there forever.
CELERY_QUEUES="${CELERY_QUEUES:-emails,campaigns,followups,scraping,celery}"
CELERY_CONCURRENCY="${CELERY_CONCURRENCY:-4}"

case "$PROCESS_TYPE" in
    worker)
        echo " Starting Celery worker..."
        echo " Queues: ${CELERY_QUEUES}"
        echo " Concurrency: ${CELERY_CONCURRENCY}"
        exec celery -A app.workers.celery_app worker \
            --loglevel="${CELERY_LOG_LEVEL:-info}" \
            --queues="${CELERY_QUEUES}" \
            --concurrency="${CELERY_CONCURRENCY}" \
            --hostname="worker@%h"
        ;;

    beat)
        echo " Starting Celery beat scheduler..."
        # Beat only publishes; the schedule lives in app/workers/celery_app.py.
        # Run exactly one of these -- a second instance double-fires every task.
        exec celery -A app.workers.celery_app beat \
            --loglevel="${CELERY_LOG_LEVEL:-info}" \
            --schedule="${CELERY_BEAT_SCHEDULE_FILE:-/tmp/celerybeat-schedule}"
        ;;

    web)
        echo " Starting OYI Backend..."

        # Fix alembic version if needed (one-time fix for removed migrations)
        echo " Fixing database version if needed..."
        python fix_db_version.py || echo "⚠️  Version fix script failed, trying migrations anyway..."

        # Run database migrations. Only the web role does this, so concurrent
        # worker/beat starts cannot race each other for the alembic lock.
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
        ;;

    *)
        echo "❌ Unknown PROCESS_TYPE: '${PROCESS_TYPE}' (expected web, worker or beat)" >&2
        exit 1
        ;;
esac

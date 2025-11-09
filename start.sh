#!/bin/bash
set -e

echo " Starting OYI Backend..."

# Run database migrations
echo " Running database migrations..."
alembic upgrade head

echo " Migrations complete!"

# Start the application - Production config for 20+ concurrent users
echo " Starting Uvicorn server..."
exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000} --workers 4 --timeout-keep-alive 75 --limit-concurrency 1000

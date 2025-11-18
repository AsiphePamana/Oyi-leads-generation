#!/bin/bash
set -e

echo " Starting OYI Backend..."

# Run database migrations
echo " Running database migrations..."
alembic upgrade head

echo " Migrations complete!"

# Start the application - Optimized for 2GB RAM (Standard plan)
echo " Starting Uvicorn server..."
echo " Workers: 4 (optimized for 2GB RAM)"
echo " Concurrency: 1000 (high performance)"
echo " Port: ${PORT:-8000}"

exec uvicorn app.main:app \
    --host 0.0.0.0 \
    --port ${PORT:-8000} \
    --workers 4 \
    --timeout-keep-alive 75 \
    --limit-concurrency 1000 \
    --access-log \
    --log-level info

#!/bin/bash
set -e

echo "🚀 Starting OYI Backend..."

# Run database migrations
echo "📊 Running database migrations..."
alembic upgrade head

echo "✅ Migrations complete!"

# Start the application - Optimized for Render Starter (512MB RAM)
echo "🌐 Starting Uvicorn server..."
echo "   Workers: 1 (optimized for 512MB RAM limit)"
echo "   Concurrency: 500 (balanced for performance)"
echo "   Port: ${PORT:-8000}"

exec uvicorn app.main:app \
    --host 0.0.0.0 \
    --port ${PORT:-8000} \
    --workers 1 \
    --timeout-keep-alive 75 \
    --limit-concurrency 500 \
    --access-log \
    --log-level info

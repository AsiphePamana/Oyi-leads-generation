#!/bin/bash
set -e

echo " Starting OYI Backend..."

# Fix alembic version if needed (one-time fix for removed migrations)
echo " Checking alembic version..."
python -c "
import os
from sqlalchemy import create_engine, text

db_url = os.environ.get('DATABASE_URL')
if db_url:
    try:
        engine = create_engine(db_url)
        with engine.connect() as conn:
            result = conn.execute(text('SELECT version_num FROM alembic_version'))
            current = result.fetchone()
            if current:
                current = current[0]
                # Check if it's a problematic version
                if current in ['1d49f5772198', 'f8a3c9d71234', 'e5a2b7c98712']:
                    print(f'Fixing problematic version: {current}')
                    conn.execute(text(\"UPDATE alembic_version SET version_num = 'd4dea0a5ef03'\"))
                    conn.commit()
                    print('Version fixed to: d4dea0a5ef03')
                else:
                    print(f'Version OK: {current}')
    except Exception as e:
        print(f'Version check skipped: {e}')
" || echo "Version check failed, continuing..."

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

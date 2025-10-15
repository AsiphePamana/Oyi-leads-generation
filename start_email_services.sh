#!/bin/bash
# Start all email services

echo "Starting email services..."
echo ""

# Check if Redis is running
if redis-cli ping > /dev/null 2>&1; then
    echo "✓ Redis is running"
else
    echo "✗ Redis is not running. Start it with: redis-server"
    exit 1
fi

echo ""
echo "Starting Celery worker..."
echo "Press Ctrl+C to stop"
echo ""

source venv/bin/activate
python celery_worker.py

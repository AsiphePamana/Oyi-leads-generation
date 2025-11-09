#!/bin/bash
# Start Celery worker and beat scheduler for automated follow-ups

echo " Starting Celery services..."

# Start Celery worker in background - Production config for 20+ concurrent users
echo "Starting Celery worker..."
celery -A app.core.celery_app worker --loglevel=info --concurrency=20 --max-tasks-per-child=1000 -Q campaigns,email,scraping,celery &
WORKER_PID=$!

# Start Celery Beat scheduler in background
echo "Starting Celery Beat scheduler..."
celery -A app.core.celery_app beat --loglevel=info &
BEAT_PID=$!

echo " Celery services started!"
echo "   Worker PID: $WORKER_PID"
echo "   Beat PID: $BEAT_PID"
echo ""
echo " Monitor tasks: celery -A app.workers.celery_app flower"
echo " Stop services: kill $WORKER_PID $BEAT_PID"
echo ""
echo "Press Ctrl+C to stop all services..."

# Wait for interrupt
trap "kill $WORKER_PID $BEAT_PID; exit" INT
wait

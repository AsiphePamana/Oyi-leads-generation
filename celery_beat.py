#!/usr/bin/env python3
"""
Celery beat (scheduler) startup script for Oyi Lead Generator

Usage:
    python celery_beat.py

This script starts the Celery beat scheduler that runs periodic tasks.
"""

import os
import sys
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from app.core.celery_app import celery_app

# Configure periodic tasks
celery_app.conf.beat_schedule = {
    # Check for campaigns to start every minute
    'schedule-campaigns': {
        'task': 'app.workers.campaign_tasks.schedule_campaigns',
        'schedule': 60.0,  # Every 60 seconds
    },
    
    # Check campaign completion every 5 minutes
    'check-campaign-completion': {
        'task': 'app.workers.campaign_tasks.check_campaign_completion',
        'schedule': 300.0,  # Every 5 minutes
    },
    
    # Process email bounces every 10 minutes
    'process-email-bounces': {
        'task': 'app.workers.email_tasks.process_email_bounces',
        'schedule': 600.0,  # Every 10 minutes
    },
    
    # Clean up old email events daily at 2 AM
    'cleanup-old-events': {
        'task': 'app.workers.email_tasks.cleanup_old_email_events',
        'schedule': 86400.0,  # Every 24 hours
        'options': {'expires': 3600}  # Task expires after 1 hour
    },
    
    # Test email configuration daily at 6 AM
    'test-email-config': {
        'task': 'app.workers.email_tasks.test_email_configuration',
        'schedule': 86400.0,  # Every 24 hours
        'options': {'expires': 1800}  # Task expires after 30 minutes
    }
}

celery_app.conf.timezone = 'UTC'

if __name__ == "__main__":
    # Start Celery beat scheduler
    celery_app.start(
        argv=[
            "beat",
            "--loglevel=info",
            "--scheduler=celery.beat:PersistentScheduler"
        ]
    )

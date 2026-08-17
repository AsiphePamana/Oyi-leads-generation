#!/usr/bin/env python3
"""
Celery beat (scheduler) startup script for Oyi Lead Generator

Usage:
    python celery_beat.py

This script starts the Celery beat scheduler that runs periodic tasks.

The schedule itself lives in app/workers/celery_app.py. This script used to
declare a second, conflicting beat_schedule; whichever entrypoint you happened
to start then decided which periodic tasks existed. Edit the schedule in the
app, not here.

Deployments use `start.sh` with PROCESS_TYPE=beat instead; this script is for
running the scheduler locally. Run only one beat instance -- a second one
double-fires every scheduled task.
"""

import os
import sys
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from app.workers.celery_app import celery_app

if __name__ == "__main__":
    # Start Celery beat scheduler
    celery_app.start(
        argv=[
            "beat",
            "--loglevel=info",
            "--scheduler=celery.beat:PersistentScheduler",
        ]
    )

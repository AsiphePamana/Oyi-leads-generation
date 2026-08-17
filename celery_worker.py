#!/usr/bin/env python3
"""
Celery worker startup script for Oyi Lead Generator

Usage:
    python celery_worker.py

This script starts a Celery worker that processes email and campaign tasks.
Make sure Redis is running before starting the worker.

Deployments use `start.sh` with PROCESS_TYPE=worker instead; this script is for
running a worker locally.
"""

import os
import sys
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from app.workers.celery_app import (
    QUEUE_CAMPAIGNS,
    QUEUE_EMAILS,
    QUEUE_FOLLOWUPS,
    QUEUE_SCRAPING,
    celery_app,
)

# Consume every queue the routes publish to, plus Celery's default queue for
# anything unrouted. Names come from the app so this cannot drift out of sync.
QUEUES = ",".join([QUEUE_EMAILS, QUEUE_CAMPAIGNS, QUEUE_FOLLOWUPS, QUEUE_SCRAPING, "celery"])

if __name__ == "__main__":
    # Start Celery worker
    celery_app.start(
        argv=[
            "worker",
            "--loglevel=info",
            "--concurrency=4",
            f"--queues={QUEUES}",
            "--hostname=worker@%h",
        ]
    )

#!/usr/bin/env python3
"""
Celery worker startup script for Oyi Lead Generator

Usage:
    python celery_worker.py

This script starts a Celery worker that processes email and campaign tasks.
Make sure Redis is running before starting the worker.
"""

import os
import sys
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from app.core.celery_app import celery_app

if __name__ == "__main__":
    # Start Celery worker
    celery_app.start(
        argv=[
            "worker",
            "--loglevel=info",
            "--concurrency=4",
            "--queues=email,campaigns,default",
            "--hostname=worker@%h"
        ]
    )

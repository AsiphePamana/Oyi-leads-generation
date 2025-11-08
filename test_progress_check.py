#!/usr/bin/env python3
"""Check if celery task progress is being updated correctly"""

import sys
from app.core.celery_app import celery_app

# Get the most recent task ID from command line
if len(sys.argv) < 2:
    print("Usage: python test_progress_check.py <task_id>")
    print("\nTo get task ID, check the frontend network tab or backend logs")
    sys.exit(1)

task_id = sys.argv[1]

# Check task status
task = celery_app.AsyncResult(task_id)

print("=" * 70)
print(f"TASK STATUS CHECK: {task_id}")
print("=" * 70)
print(f"State: {task.state}")
print(f"Ready: {task.ready()}")
print(f"Successful: {task.successful() if task.ready() else 'N/A'}")
print()

if task.state == 'PROGRESS':
    print("PROGRESS INFO:")
    if task.info:
        print(f"  Current: {task.info.get('current', 'N/A')}")
        print(f"  Total: {task.info.get('total', 'N/A')}")
        print(f"  Percentage: {task.info.get('percentage', 'N/A')}%")
        print(f"  ETA: {task.info.get('eta_seconds', 'N/A')} seconds")
        print(f"  Status: {task.info.get('status', 'N/A')}")
    else:
        print("  No info available")
elif task.state == 'SUCCESS':
    print("RESULT:")
    print(f"  {task.result}")
elif task.state == 'FAILURE':
    print("ERROR:")
    print(f"  {task.info}")
else:
    print(f"Task is in state: {task.state}")

print("=" * 70)

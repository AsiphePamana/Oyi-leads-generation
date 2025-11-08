#!/usr/bin/env python3
"""Verify that the new scraping code is loaded"""

import inspect
from app.workers.scraping_tasks import scrape_google_places_task

# Get the source code
source = inspect.getsource(scrape_google_places_task)

# Check for new code markers
has_time_import = 'import time' in source
has_start_time = 'start_time = time.time()' in source
has_realtime_update = 'Update progress immediately (real-time)' in source
has_percentage = 'percentage = int((leads_with_emails / max_results) * 100)' in source

print("=" * 70)
print("CODE VERIFICATION")
print("=" * 70)
print(f"✅ Has time import: {has_time_import}")
print(f"✅ Has start_time tracking: {has_start_time}")
print(f"✅ Has real-time progress comments: {has_realtime_update}")
print(f"✅ Has percentage calculation: {has_percentage}")
print("=" * 70)

if all([has_time_import, has_start_time, has_realtime_update, has_percentage]):
    print("✅ NEW CODE IS LOADED! Real-time progress should work!")
else:
    print("❌ OLD CODE STILL LOADED! Need to restart Celery again!")
    print("\nMissing features:")
    if not has_time_import:
        print("  - time import")
    if not has_start_time:
        print("  - start_time tracking")
    if not has_realtime_update:
        print("  - real-time update comments")
    if not has_percentage:
        print("  - percentage calculation")

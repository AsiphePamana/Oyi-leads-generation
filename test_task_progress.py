#!/usr/bin/env python3
"""Test that task progress updates are working"""

import time
from app.core.celery_app import celery_app
from celery import current_task

@celery_app.task(bind=True)
def test_progress_task(self):
    """Test task that updates progress"""
    print(f"Task started: {self.request.id}")
    
    for i in range(1, 6):
        time.sleep(2)  # Simulate work
        
        percentage = int((i / 5) * 100)
        eta = (5 - i) * 2  # Remaining seconds
        
        print(f"Updating progress: {i}/5 ({percentage}%), ETA: {eta}s")
        
        self.update_state(
            state='PROGRESS',
            meta={
                'current': i,
                'total': 5,
                'percentage': percentage,
                'eta_seconds': eta,
                'status': f'Found {i}/5 items'
            }
        )
    
    print("Task complete!")
    return {'success': True, 'total': 5}

if __name__ == '__main__':
    print("Starting test task...")
    result = test_progress_task.delay()
    print(f"Task ID: {result.id}")
    print(f"\nCheck progress at: http://192.168.0.240:8000/api/v1/scraping/status/{result.id}")
    print("\nYou can also check with:")
    print(f"  curl -H 'Authorization: Bearer YOUR_TOKEN' http://192.168.0.240:8000/api/v1/scraping/status/{result.id}")

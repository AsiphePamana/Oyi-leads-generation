"""
Celery application configuration
Handles background tasks and scheduled jobs
"""

from celery import Celery
from celery.schedules import crontab
from app.core.config import settings

# Initialize Celery
celery_app = Celery(
    "oyi_lead_generator",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=[
        'app.workers.email_tasks',
        'app.workers.followup_tasks',
        'app.workers.scraping_tasks',
        'app.workers.email_automation_tasks',
        'app.workers.campaign_tasks'
    ]
)

# Celery configuration
celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    task_track_started=True,
    task_time_limit=60 * 60,  # 60 minutes - allows large lead requests
    task_soft_time_limit=55 * 60,  # 55 minutes - soft warning before hard limit
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=1000,
)

# Celery Beat schedule for periodic tasks
celery_app.conf.beat_schedule = {
    # Send scheduled emails every 5 minutes
    'send-scheduled-emails': {
        'task': 'app.workers.email_automation_tasks.send_scheduled_emails',
        'schedule': crontab(minute='*/5'),  # Every 5 minutes
    },
    # Check for email responses every 15 minutes
    'poll-email-responses': {
        'task': 'app.workers.email_automation_tasks.poll_email_responses',
        'schedule': crontab(minute='*/15'),  # Every 15 minutes
    },
    # Check for follow-ups every 10 minutes (OLD - checks EmailSend table)
    'check-pending-followups': {
        'task': 'app.workers.followup_tasks.check_pending_followups',
        'schedule': crontab(minute='*/10'),  # Every 10 minutes
    },
    # Process scheduled follow-ups every 10 minutes (NEW - processes FollowUp table)
    'process-scheduled-followups': {
        'task': 'app.workers.followup_tasks.process_scheduled_followups',
        'schedule': crontab(minute='*/10'),  # Every 10 minutes
    },
    # Process scheduled campaigns every 5 minutes
    'process-scheduled-campaigns': {
        'task': 'app.workers.campaign_tasks.process_scheduled_campaigns',
        'schedule': crontab(minute='*/5'),  # Every 5 minutes
    },
    # Retry failed emails every hour
    'retry-failed-emails': {
        'task': 'app.workers.email_automation_tasks.retry_failed_emails',
        'schedule': crontab(minute=0),  # Every hour
    },
    # Clean up old tracking data daily at 2 AM
    'cleanup-old-tracking-data': {
        'task': 'app.workers.email_tasks.cleanup_old_tracking_data',
        'schedule': crontab(hour=2, minute=0),  # Daily at 2 AM
    },
    # Update campaign statistics every hour
    'update-campaign-statistics': {
        'task': 'app.workers.campaign_tasks.update_campaign_statistics',
        'schedule': crontab(minute=0),  # Every hour
    },
    # Check campaign completion every 2 minutes
    'check-campaign-completion': {
        'task': 'app.workers.campaign_tasks.check_campaign_completion',
        'schedule': crontab(minute='*/2'),  # Every 2 minutes
    },
    # Clean up completed tasks daily at 3 AM
    'cleanup-completed-tasks': {
        'task': 'app.workers.email_automation_tasks.cleanup_completed_tasks',
        'schedule': crontab(hour=3, minute=0),  # Daily at 3 AM
    },
}

# Task routes (distribute tasks across queues)
celery_app.conf.task_routes = {
    'app.workers.email_tasks.*': {'queue': 'emails'},
    'app.workers.email_automation_tasks.*': {'queue': 'emails'},
    'app.workers.campaign_tasks.*': {'queue': 'campaigns'},
    'app.workers.followup_tasks.*': {'queue': 'followups'},
    'app.workers.scraping_tasks.*': {'queue': 'scraping'},
}

if __name__ == '__main__':
    celery_app.start()

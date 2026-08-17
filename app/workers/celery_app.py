"""
Celery application configuration
Handles background tasks and scheduled jobs

This is the project's only Celery app; ``app.core.celery_app`` re-exports it.
There used to be two instances with different brokers and different
``task_routes``, so whether a task reached a worker depended on which module
had imported which app. Keep it as one.
"""

from celery import Celery
from celery.schedules import crontab
from app.core.config import settings

# Queue names. Worker deployments must consume exactly these -- a task routed
# to a queue nobody consumes is accepted by the broker and then sits there
# forever, which looks identical to a task that is merely slow.
QUEUE_EMAILS = 'emails'
QUEUE_CAMPAIGNS = 'campaigns'
QUEUE_FOLLOWUPS = 'followups'
QUEUE_SCRAPING = 'scraping'

# Every module holding @celery_app.task functions. A module missing from here
# is not imported at worker startup, so its tasks never register.
TASK_MODULES = [
    'app.workers.email_tasks',
    'app.workers.email_automation_tasks',
    'app.workers.email_queue_tasks',
    'app.workers.campaign_tasks',
    'app.workers.followup_tasks',
    'app.workers.scraping_tasks',
    'app.workers.verification_tasks',
]

# Initialize Celery
celery_app = Celery(
    "oyi_lead_generator",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=TASK_MODULES,
)

# Celery configuration
celery_app.conf.update(
    # Broker connection settings
    broker_connection_retry_on_startup=True,

    # Task serialization
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,

    # Task execution
    task_track_started=True,
    task_always_eager=False,  # Set to True for testing
    task_eager_propagates=True,
    task_time_limit=60 * 60,  # 60 minutes - allows large lead requests
    task_soft_time_limit=55 * 60,  # 55 minutes - soft warning before hard limit

    # Result backend settings
    result_expires=3600,  # 1 hour

    # Worker settings
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=1000,

    # Retry settings
    task_default_retry_delay=60,  # 1 minute
    task_max_retries=3,

    # Monitoring
    worker_send_task_events=True,
    task_send_sent_event=True,

    # Rate limiting
    task_annotations={
        "app.workers.email_tasks.send_single_email": {
            "rate_limit": f"{settings.EMAIL_RATE_LIMIT_PER_MINUTE}/m"
        },
        "app.workers.email_tasks.send_campaign_batch": {
            "rate_limit": "10/m"  # 10 batches per minute
        },
        # Scraping rate limits (prevent overwhelming external APIs)
        "app.workers.scraping_tasks.scrape_google_places_task": {
            "rate_limit": "60/m"  # Max 60 scraping tasks per minute (supports 60 concurrent users)
        },
        "app.workers.scraping_tasks.scrape_linkedin_profiles_task": {
            "rate_limit": "10/m"  # LinkedIn is more restrictive
        },
        "app.workers.scraping_tasks.scrape_facebook_pages_task": {
            "rate_limit": "10/m"  # Facebook is more restrictive
        },
    },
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
    'app.workers.email_tasks.*': {'queue': QUEUE_EMAILS},
    'app.workers.email_automation_tasks.*': {'queue': QUEUE_EMAILS},
    'app.workers.email_queue_tasks.*': {'queue': QUEUE_EMAILS},
    'app.workers.verification_tasks.*': {'queue': QUEUE_EMAILS},
    'app.workers.campaign_tasks.*': {'queue': QUEUE_CAMPAIGNS},
    'app.workers.followup_tasks.*': {'queue': QUEUE_FOLLOWUPS},
    'app.workers.scraping_tasks.*': {'queue': QUEUE_SCRAPING},
}

if __name__ == '__main__':
    celery_app.start()

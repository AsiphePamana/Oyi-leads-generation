from celery import Celery
from app.core.config import settings

# Create Celery instance
celery_app = Celery(
    "oyi_lead_generator",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
    include=[
        "app.workers.email_tasks",
        "app.workers.campaign_tasks",
        "app.workers.scraping_tasks",
        "app.workers.email_queue_tasks"
    ]
)

# Celery configuration
celery_app.conf.update(
    # Broker connection settings
    broker_connection_retry_on_startup=True,  # Fix for Celery warning
    
    # Task routing
    task_routes={
        "app.workers.email_tasks.*": {"queue": "email"},
        "app.workers.campaign_tasks.*": {"queue": "campaigns"},
        "app.workers.scraping_tasks.*": {"queue": "scraping"},
    },
    
    # Task serialization
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    
    # Task execution
    task_always_eager=False,  # Set to True for testing
    task_eager_propagates=True,
    
    # Result backend settings
    result_expires=3600,  # 1 hour
    
    # Worker settings
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=1000,
    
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
            "rate_limit": "20/m"  # Max 20 scraping tasks per minute (supports 20 concurrent users)
        },
        "app.workers.scraping_tasks.scrape_linkedin_profiles_task": {
            "rate_limit": "10/m"  # LinkedIn is more restrictive
        },
        "app.workers.scraping_tasks.scrape_facebook_pages_task": {
            "rate_limit": "10/m"  # Facebook is more restrictive
        }
    },
    
    # Retry settings
    task_default_retry_delay=60,  # 1 minute
    task_max_retries=3,
    
    # Monitoring
    worker_send_task_events=True,
    task_send_sent_event=True,
)

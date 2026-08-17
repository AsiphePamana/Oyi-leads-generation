"""Compatibility import path for the project's Celery app.

Task modules and API routers import the app from here, while the worker and
beat entrypoints load ``app.workers.celery_app``. Those were once two separate
Celery instances with different brokers and different ``task_routes``: tasks
published through this module were routed to an ``email`` queue that no worker
consumed, so campaign batches were accepted by the broker and never ran.

Both paths now resolve to the same instance. Configure Celery in
``app.workers.celery_app``.
"""

from app.workers.celery_app import celery_app

__all__ = ["celery_app"]

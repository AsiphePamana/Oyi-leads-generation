#!/bin/bash
# Liveness probe for all three roles (see start.sh).
#
# The image runs as web, worker or beat. Only web serves HTTP, so probing
# /health in a worker would report the container unhealthy forever and get it
# restarted in a loop.
set -e

case "${PROCESS_TYPE:-web}" in
    worker)
        # Ask this container's own worker to answer over the broker. Covers
        # both "the process is alive" and "the broker is reachable", which is
        # what actually matters for a worker.
        celery -A app.workers.celery_app inspect ping \
            --destination "worker@$(hostname)" --timeout 10 >/dev/null
        ;;

    beat)
        # Beat exposes no inspect interface; confirm the scheduler is running.
        pgrep -f "celery.*beat" >/dev/null
        ;;

    *)
        curl -f "http://localhost:${PORT:-8000}/health" >/dev/null
        ;;
esac

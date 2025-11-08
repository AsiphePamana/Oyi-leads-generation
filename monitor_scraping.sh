#!/bin/bash
# Monitor scraping in real-time

echo "=========================================="
echo "  REAL-TIME SCRAPING MONITOR"
echo "=========================================="
echo ""
echo "📡 Monitoring Celery logs for scraping progress..."
echo "   Press Ctrl+C to stop"
echo ""
echo "Looking for:"
echo "  • Starting messages"
echo "  • Complete lead creations"
echo "  • Target reached messages"
echo "  • Batch completion"
echo ""
echo "=========================================="
echo ""

# Monitor the log file
tail -f /tmp/celery.log 2>/dev/null | grep --line-buffered -E "Starting\.\.\.|✅ Created COMPLETE|🎯 Target reached|Batch.*complete:|Found [0-9]+/[0-9]+ complete|Initial progress|Task.*scrape_google_places_task|ERROR" | while read line; do
    # Add timestamp
    echo "[$(date '+%H:%M:%S')] $line"
done

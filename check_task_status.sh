#!/bin/bash
# Check the status of a scraping task

if [ -z "$1" ]; then
    echo "Usage: ./check_task_status.sh <task_id>"
    echo ""
    echo "Example:"
    echo "  ./check_task_status.sh abc123-def456-ghi789"
    echo ""
    echo "To get the task ID:"
    echo "  1. Check browser DevTools → Network tab"
    echo "  2. Look for POST to /api/v1/scraping/google-places"
    echo "  3. The response contains 'task_id'"
    exit 1
fi

TASK_ID=$1
PROJECT_DIR="/home/asiphepamana/Documents/Development/Oyi Lead Generation/Oyi-backend/Oyi-leads-generation"
cd "$PROJECT_DIR"

echo "=========================================="
echo "  TASK STATUS CHECK"
echo "=========================================="
echo ""
echo "Task ID: $TASK_ID"
echo ""

source venv/bin/activate

python -c "
from app.core.celery_app import celery_app
import json

task_id = '$TASK_ID'
task = celery_app.AsyncResult(task_id)

print(f'State: {task.state}')
print(f'Ready: {task.ready()}')
print()

if task.state == 'PROGRESS':
    print('📊 PROGRESS INFO:')
    if task.info:
        info = task.info
        current = info.get('current', 0)
        total = info.get('total', 0)
        percentage = info.get('percentage', 0)
        eta = info.get('eta_seconds', 0)
        status = info.get('status', 'N/A')
        
        print(f'   Current: {current}/{total}')
        print(f'   Percentage: {percentage}%')
        print(f'   ETA: {eta} seconds ({eta//60}m {eta%60}s)')
        print(f'   Status: {status}')
    else:
        print('   ❌ No progress info available')
        
elif task.state == 'SUCCESS':
    print('✅ COMPLETED!')
    if task.result:
        result = task.result
        print(f'   Success: {result.get(\"success\", \"N/A\")}')
        print(f'   Leads created: {result.get(\"leads_created\", \"N/A\")}')
        print(f'   Enriched: {result.get(\"enriched\", \"N/A\")}')
        if 'error' in result:
            print(f'   Error: {result.get(\"error\")}')
            
elif task.state == 'FAILURE':
    print('❌ FAILED!')
    print(f'   Error: {task.info}')
    
elif task.state == 'PENDING':
    print('⏳ PENDING - Task not started yet or doesn\\'t exist')
    
else:
    print(f'⚠️  Unknown state: {task.state}')
"

echo ""
echo "=========================================="

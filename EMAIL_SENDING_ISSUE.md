# 🐛 Email Sending Issue - Celery Worker Not Running

## ❌ **PROBLEM: Emails Not Being Sent**

**Timestamp:** October 22, 2025 7:00 PM

---

## 🔍 **SYMPTOMS:**

From the screenshot:
- ✅ Campaign created successfully
- ✅ Campaign status: "scheduled"
- ❌ **Recipients: 0** (should be 1)
- ❌ **Emails Sent: 0** (should have sent)
- ❌ **Campaign never started**

---

## 🎯 **ROOT CAUSE:**

### **Celery Worker is NOT Running!**

The application uses **Celery** for background tasks (email sending), but the Celery worker process is not started.

### **How It's Supposed to Work:**

```
1. User creates campaign
   ↓
2. Backend saves campaign to database
   ↓
3. Backend calls: start_campaign.delay(campaign_id)
   ↓
4. Celery queues the task
   ↓
5. Celery Worker picks up the task
   ↓
6. Worker creates email_send records
   ↓
7. Worker sends emails in batches
   ↓
8. Campaign status updates to "running" → "completed"
```

### **What's Actually Happening:**

```
1. User creates campaign ✅
   ↓
2. Backend saves campaign to database ✅
   ↓
3. Backend calls: start_campaign.delay(campaign_id) ✅
   ↓
4. Celery queues the task ✅
   ↓
5. ❌ NO WORKER TO PICK UP THE TASK!
   ↓
6. ❌ Task sits in queue forever
   ↓
7. ❌ Emails never sent
   ↓
8. ❌ Campaign stays "scheduled"
```

---

## 📊 **EVIDENCE:**

### **1. Campaign Details:**
```json
{
  "id": 5,
  "name": "test",
  "status": "scheduled",  ← Should be "running" or "completed"
  "target_lead_ids": "[27]",  ← Has 1 lead
  "send_immediately": true,  ← Should send right away
  "total_recipients": 0,  ← Should be 1
  "emails_sent": 0,  ← Should be 1
  "started_at": null  ← Should have timestamp
}
```

### **2. No Celery Worker Running:**
```bash
$ ps aux | grep -E "celery|worker"
# No celery processes found!
```

### **3. Code Confirms Celery Usage:**
```python
# app/api/v1/campaigns.py
from app.workers.campaign_tasks import start_campaign

# After creating campaign:
start_campaign.delay(campaign.id)  # Queues Celery task
```

---

## ✅ **SOLUTION:**

### **Start the Celery Worker!**

The Celery worker needs to be running alongside the FastAPI server.

### **How to Start:**

**Option 1: Simple Start**
```bash
cd /path/to/Oyi-leads-generation
source venv/bin/activate
celery -A app.core.celery_app worker --loglevel=info
```

**Option 2: With Beat (for scheduled tasks)**
```bash
celery -A app.core.celery_app worker --beat --loglevel=info
```

**Option 3: Separate Processes (Recommended)**
```bash
# Terminal 1: Start Worker
celery -A app.core.celery_app worker --loglevel=info

# Terminal 2: Start Beat (scheduler)
celery -A app.core.celery_app beat --loglevel=info

# Terminal 3: FastAPI server (already running)
uvicorn app.main:app --reload
```

---

## 🔧 **WHAT CELERY DOES:**

### **Background Tasks:**
1. **Campaign Sending** - `start_campaign`
2. **Email Batching** - `send_campaign_batch`
3. **Single Emails** - `send_single_email`
4. **Follow-ups** - `send_followup_email`
5. **Scheduled Campaigns** - `check_scheduled_campaigns`
6. **Email Tracking** - Various tracking tasks

### **Why It's Needed:**
- ✅ Sends emails asynchronously
- ✅ Handles large batches
- ✅ Retries on failure
- ✅ Rate limiting
- ✅ Scheduled sending
- ✅ Don't block API requests

---

## 📝 **CONFIGURATION:**

### **Check Celery Config:**
```python
# app/core/celery_app.py
celery_app = Celery(
    "oyi_worker",
    broker=settings.CELERY_BROKER_URL,  # Redis or RabbitMQ
    backend=settings.CELERY_RESULT_BACKEND
)
```

### **Required Environment Variables:**
```bash
# .env file
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0
```

### **Check if Redis is Running:**
```bash
redis-cli ping
# Should return: PONG
```

If Redis not installed:
```bash
sudo dnf install redis  # Fedora
sudo systemctl start redis
sudo systemctl enable redis
```

---

## 🚀 **QUICK FIX:**

### **Step 1: Check Redis**
```bash
redis-cli ping
```

### **Step 2: Start Celery Worker**
```bash
cd /home/asiphepamana/Documents/Development/Oyi\ Lead\ Generation/Oyi-backend/Oyi-leads-generation
source venv/bin/activate
celery -A app.core.celery_app worker --loglevel=info
```

### **Step 3: Test Campaign**
1. Create a new campaign
2. Watch Celery worker logs
3. Should see: "Starting campaign X"
4. Emails should be sent
5. Campaign status should update

---

## 🔍 **DEBUGGING:**

### **Check Celery Tasks:**
```python
# In Python shell
from app.core.celery_app import celery_app

# List registered tasks
print(celery_app.tasks.keys())

# Check active tasks
i = celery_app.control.inspect()
print(i.active())
print(i.scheduled())
print(i.reserved())
```

### **Check Campaign Status:**
```bash
# After starting worker, check if campaign progresses
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/v1/campaigns/5
```

---

## ⚠️ **ALTERNATIVE: FastAPI BackgroundTasks**

If you don't want to use Celery, you can modify the code to use FastAPI's built-in BackgroundTasks:

```python
# app/api/v1/campaigns.py
@router.post("/")
async def create_campaign(
    campaign_data: CampaignCreate,
    background_tasks: BackgroundTasks,  # Add this
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # ... create campaign ...
    
    # Instead of:
    # start_campaign.delay(campaign.id)
    
    # Use:
    background_tasks.add_task(send_campaign_sync, campaign.id, db)
```

**Pros:**
- ✅ No Celery/Redis needed
- ✅ Simpler setup

**Cons:**
- ❌ No retries
- ❌ No task queue
- ❌ No distributed workers
- ❌ Tasks lost if server restarts

---

## 📊 **SUMMARY:**

### **Problem:**
- ❌ Emails not being sent
- ❌ Campaigns stay "scheduled"
- ❌ Recipients count stays 0

### **Root Cause:**
- ❌ Celery worker not running
- ❌ Tasks queued but never executed

### **Solution:**
- ✅ Start Celery worker
- ✅ Ensure Redis is running
- ✅ Check environment variables

### **Commands:**
```bash
# Start Redis
sudo systemctl start redis

# Start Celery Worker
cd /path/to/project
source venv/bin/activate
celery -A app.core.celery_app worker --loglevel=info
```

---

## 🎯 **NEXT STEPS:**

1. **Check Redis:** `redis-cli ping`
2. **Start Celery Worker:** `celery -A app.core.celery_app worker --loglevel=info`
3. **Create Test Campaign:** Send to 1 lead
4. **Watch Logs:** Should see "Starting campaign"
5. **Verify:** Check emails_sent count

---

**Status:** ❌ **CELERY WORKER NOT RUNNING**  
**Impact:** **HIGH - No emails can be sent**  
**Priority:** **CRITICAL**  
**Fix:** **Start Celery worker process**

**Last Update:** October 22, 2025 7:00 PM

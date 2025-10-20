# Email Reply & AI Auto-Response Setup Guide

## 🔍 Issues Identified

### 1. ✅ Reply-To Address (FIXED)
**Problem:** All campaign emails had hardcoded `Reply-To: asiphe.pamana@sics.co.za`

**Solution:** Modified email service to use campaign creator's email as reply-to address.

**Status:** ✅ **FIXED** - Replies now go to the user who created the campaign.

---

### 2. ❌ Email Response Detection (NOT WORKING)
**Problem:** System doesn't check for email replies because IMAP is not configured.

**Why it's not working:**
- IMAP credentials are missing from `.env` file
- System can't connect to email inbox to check for replies
- Even though replies have correct Reply-To header, they sit in the inbox undetected

**Solution Required:** Configure IMAP settings (see below)

---

### 3. ❌ AI Auto-Reply (NOT WORKING)
**Problem:** AI doesn't automatically reply to recipients because:
1. Email responses aren't being detected (IMAP not configured)
2. The `poll_email_responses` task wasn't scheduled

**Solution Applied:**
- ✅ Added `poll_email_responses` to Celery Beat schedule (runs every 15 minutes)
- ❌ Still needs IMAP configuration to work

---

## 🔧 How to Fix Email Reply Detection

### Step 1: Configure IMAP Settings

Add these lines to your `.env` file:

```bash
# IMAP Configuration (for checking email replies)
IMAP_HOST=imap.gmail.com
IMAP_PORT=993
IMAP_USERNAME=asiphe.pamana@sics.co.za
IMAP_PASSWORD=your_app_password_here
IMAP_USE_SSL=true
IMAP_POLL_INTERVAL=900
```

### Step 2: Generate Gmail App Password

If using Gmail, you need an **App Password** (not your regular password):

1. Go to https://myaccount.google.com/security
2. Enable 2-Step Verification (if not already enabled)
3. Go to "App passwords" section
4. Generate a new app password for "Mail"
5. Copy the 16-character password
6. Use it as `IMAP_PASSWORD` in `.env`

### Step 3: Restart Services

```bash
# Stop all services
pkill -f "uvicorn|celery"

# Start backend
source venv/bin/activate
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload > logs/backend.log 2>&1 &

# Start Celery Worker (with all queues)
celery -A app.core.celery_app worker \
  --loglevel=info \
  --queues=email,campaigns,scraping,celery \
  --logfile="logs/Celery Worker.log" > /dev/null 2>&1 &

# Start Celery Beat (for scheduled tasks)
celery -A app.core.celery_app beat \
  --loglevel=info \
  --logfile="logs/Celery Beat.log" > /dev/null 2>&1 &
```

---

## 📊 How It Works (Once Configured)

### Email Reply Flow:

1. **Recipient receives campaign email**
   - Email has `Reply-To: [campaign_creator@email.com]`

2. **Recipient clicks "Reply" and sends response**
   - Reply goes to campaign creator's inbox

3. **Celery Beat triggers `poll_email_responses` (every 15 min)**
   - Connects to inbox via IMAP
   - Fetches unread emails from last 7 days
   - Checks if email is a reply to a sent campaign

4. **System detects reply**
   - Matches reply to original `EmailSend` record
   - Creates `EmailResponse` record in database
   - Analyzes sentiment and intent with AI

5. **AI generates auto-reply**
   - Uses OpenAI to generate contextual response
   - Sends reply back to recipient
   - Marks response as handled

---

## 🧪 Testing the Setup

### 1. Verify IMAP Connection

```bash
source venv/bin/activate
python << 'EOF'
from app.services.imap_service import imap_service

if imap_service.is_available():
    print("✅ IMAP is configured and available")
    emails = imap_service.fetch_unread_emails(limit=5)
    print(f"Found {len(emails)} unread emails")
else:
    print("❌ IMAP is not configured")
EOF
```

### 2. Manually Trigger Response Polling

```bash
source venv/bin/activate
python << 'EOF'
from app.workers.email_automation_tasks import poll_email_responses
result = poll_email_responses.delay()
print(f"Task queued: {result.id}")
EOF
```

### 3. Check Celery Beat Schedule

```bash
tail -f "logs/Celery Beat.log" | grep poll_email_responses
```

You should see:
```
Scheduler: Sending due task poll_email_responses_15min
```

---

## 📝 Current Status Summary

| Feature | Status | Notes |
|---------|--------|-------|
| Reply-To Header | ✅ Working | Uses campaign creator's email |
| IMAP Configuration | ❌ Missing | Need to add to .env |
| Email Response Detection | ❌ Not Working | Requires IMAP |
| AI Auto-Reply | ❌ Not Working | Requires IMAP + OpenAI |
| Celery Beat Schedule | ✅ Fixed | Task now scheduled every 15 min |

---

## 🚀 Next Steps

1. **Add IMAP credentials to `.env`**
2. **Restart Celery Beat** (to pick up new schedule)
3. **Test IMAP connection** (using test script above)
4. **Send a test campaign** and reply to it
5. **Wait 15 minutes** or manually trigger `poll_email_responses`
6. **Check logs** for response detection

---

## 🔍 Troubleshooting

### "IMAP not configured" in logs
- Check `.env` has all IMAP settings
- Verify IMAP_USERNAME and IMAP_PASSWORD are set
- Restart backend and Celery services

### "Authentication failed"
- Gmail: Use App Password, not regular password
- Outlook: Enable IMAP in settings
- Check username is full email address

### "No unread emails found"
- System only checks unread emails from last 7 days
- Mark test emails as unread if testing
- Check IMAP folder is "INBOX"

### AI not replying
- Check OpenAI API key is set: `OPENAI_API_KEY`
- Check logs for AI generation errors
- Verify `AI_EMAIL_GENERATION_ENABLED=true`

---

## 📚 Related Files

- **Email Service:** `app/services/email_service.py`
- **IMAP Service:** `app/services/imap_service.py`
- **Email Tasks:** `app/workers/email_automation_tasks.py`
- **Config:** `app/core/config.py`
- **Environment:** `.env`

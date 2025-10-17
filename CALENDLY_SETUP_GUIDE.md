# 📅 Calendly Integration Setup Guide

## 🚀 Quick Setup (5 minutes)

### Step 1: Get Calendly API Key
1. Go to https://calendly.com/integrations/api_webhooks
2. Click "Generate New Token"
3. Copy the API key

### Step 2: Get Your URIs
- User URI: Found on same page (format: `https://api.calendly.com/users/XXXXX`)
- Event Type URI: Go to Event Types, select one, copy URI

### Step 3: Add to .env
```bash
CALENDLY_API_KEY=your_api_key_here
CALENDLY_USER_URI=https://api.calendly.com/users/XXXXX
CALENDLY_EVENT_TYPE_URI=https://api.calendly.com/event_types/XXXXX
CALENDLY_WEBHOOK_SECRET=random_secret_string
```

### Step 4: Restart Backend
```bash
uvicorn app.main:app --reload
```

### Step 5: Test
```bash
curl http://localhost:8000/api/v1/meetings/status
```

## ✅ Done!

Meeting scheduling is now integrated with AI responses.

## 📚 API Endpoints

- `GET /api/v1/meetings/status` - Check configuration
- `GET /api/v1/meetings/event-types` - List event types
- `POST /api/v1/meetings/create-link` - Create scheduling link
- `GET /api/v1/meetings/scheduled-events` - View meetings
- `POST /api/v1/meetings/webhook` - Webhook handler

## 🔄 Automatic Workflow

1. Lead requests meeting in email
2. AI detects intent
3. System creates Calendly link
4. AI generates invitation email
5. Lead books meeting
6. Webhook updates lead status
7. You get notified

## 💡 Features

- ✅ AI-powered meeting detection
- ✅ Automatic link generation
- ✅ Personalized invitations
- ✅ Webhook integration
- ✅ Lead status updates

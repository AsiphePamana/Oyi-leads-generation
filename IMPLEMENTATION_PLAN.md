# 🎯 IMPLEMENTATION PLAN - TOP 5 PRIORITIES

**Start Date:** October 16, 2025  
**Target Completion:** 8-10 weeks

---

## 📋 **IMPLEMENTATION ORDER**

### **Foundation First (Week 1):**
1. ✅ Celery + Redis setup (needed for all async tasks)
2. ✅ Email service configuration
3. ✅ Settings page (SMTP config)

### **Then Core Features (Weeks 2-8):**
4. Lead Scraping Implementation
5. AI Integration
6. Email Automation
7. Target Market (integrate into Lead Generation page)

---

## 🔧 **WEEK 1: FOUNDATION SETUP**

### **Day 1-2: Celery + Redis Configuration**

**Files to Create/Modify:**
- `/app/core/celery_app.py` - Celery configuration
- `/app/workers/tasks.py` - Task definitions
- `/requirements.txt` - Add celery, redis dependencies
- `/docker-compose.yml` - Add Redis and Celery services

**Tasks:**
- [x] Install Celery and Redis
- [x] Configure Celery with Redis broker
- [x] Create task queue structure
- [x] Test basic task execution

### **Day 3-4: Settings Page (Frontend + Backend)**

**Backend:**
- `/app/api/v1/settings.py` - Settings API
- `/app/models/user_settings.py` - User settings model

**Frontend:**
- `/frontend/src/pages/Settings.tsx` - Settings page
- SMTP configuration form
- Profile settings form
- Test email button

**Features:**
- SMTP host, port, username, password
- Email signature
- Profile info (name, company, timezone)
- Notification preferences

### **Day 5: Email Service Setup**

**Files:**
- `/app/services/email_service.py` - Enhanced email service
- Support for user SMTP or default SMTP
- Email validation
- Test email functionality

---

## 🕷️ **WEEKS 2-3: LEAD SCRAPING IMPLEMENTATION**

### **Approach Decision:**
**Option A: Use Official APIs (RECOMMENDED)**
- Google Places API
- LinkedIn Sales Navigator API
- Facebook Graph API
- Third-party: Apollo.io, ZoomInfo

**Option B: Web Scraping (Legal risks)**
- Playwright/Selenium
- Proxy rotation
- Rate limiting

**Decision:** Start with APIs, add scraping as optional

### **Implementation:**

**Week 2:**
- [ ] Google Places API integration
- [ ] Data enrichment (Hunter.io for emails)
- [ ] Celery tasks for async scraping
- [ ] Progress tracking

**Week 3:**
- [ ] LinkedIn API integration (if available)
- [ ] Facebook API integration
- [ ] Error handling & retry logic
- [ ] Testing with real data

**Files to Create:**
- `/app/services/scraping/google_places.py`
- `/app/services/scraping/linkedin.py`
- `/app/services/scraping/facebook.py`
- `/app/services/enrichment_service.py`
- `/app/workers/scraping_tasks.py`

---

## 🤖 **WEEKS 4-5: AI INTEGRATION**

### **Week 4: OpenAI Setup & Email Generation**

**Backend:**
- `/app/services/ai_service.py` - AI service class
- `/app/api/v1/ai.py` - AI endpoints (enhance existing)
- OpenAI API key management
- Cost tracking

**Features:**
- [ ] Email generation from lead data
- [ ] Template personalization
- [ ] Tone adjustment (professional/casual)
- [ ] Multi-language support

**Frontend:**
- [ ] AI email writer in campaign creation
- [ ] "Generate with AI" button
- [ ] Preview & edit AI output
- [ ] Save as template

### **Week 5: Response Analysis & Auto-Reply**

**Backend:**
- `/app/services/response_analyzer.py`
- `/app/workers/email_response_tasks.py`

**Features:**
- [ ] IMAP polling for responses
- [ ] Intent classification (interested/not interested/meeting request)
- [ ] Sentiment analysis
- [ ] Auto-reply generation
- [ ] Meeting scheduling detection

**Frontend:**
- [ ] Response inbox
- [ ] AI suggestions for replies
- [ ] Meeting scheduling UI

---

## 📧 **WEEKS 6-7: EMAIL AUTOMATION**

### **Week 6: Celery Email Workers**

**Backend:**
- `/app/workers/email_tasks.py` - Email sending tasks
- `/app/workers/followup_tasks.py` - Follow-up tasks
- Celery Beat configuration

**Features:**
- [ ] Batch email sending (50 per batch)
- [ ] Rate limiting per user
- [ ] Email queue management
- [ ] Delivery tracking

**Implementation:**
- [ ] Send campaign task
- [ ] Schedule follow-up task
- [ ] Check response task
- [ ] Update lead status task

### **Week 7: Scheduled Sending & IMAP Polling**

**Backend:**
- `/app/services/imap_service.py` - IMAP client
- `/app/workers/imap_tasks.py` - Response polling

**Features:**
- [ ] Scheduled campaign sending
- [ ] Follow-up automation (Day 4, Day 11)
- [ ] IMAP polling every 5 minutes
- [ ] Response matching to campaigns
- [ ] Email tracking pixels
- [ ] Link tracking wrapper

**Frontend:**
- [ ] Campaign scheduler
- [ ] Follow-up timeline view
- [ ] Response notifications

---

## 🎯 **WEEK 8: TARGET MARKET INTEGRATION**

### **Integration into Lead Generation Page**

**Backend:**
- `/app/models/target_market.py` - Target market model
- `/app/api/v1/target_markets.py` - CRUD endpoints

**Frontend Enhancement:**
- Modify `/frontend/src/pages/LeadGeneration.tsx`

**Features:**
- [ ] Save target market form
- [ ] Industry dropdown (searchable)
- [ ] Location autocomplete (Google Places)
- [ ] Keywords/filters
- [ ] Saved targets list (sidebar or dropdown)
- [ ] Quick load saved target
- [ ] Edit/delete saved targets

**UI Layout:**
```
┌─────────────────────────────────────┐
│  Lead Generation                    │
├─────────────────────────────────────┤
│  [Saved Targets ▼]  [+ New Target]  │
│                                     │
│  Industry: [Dropdown with search]   │
│  Location: [Autocomplete]           │
│  Keywords: [Tag input]              │
│                                     │
│  [Save Target] [Generate Leads]     │
└─────────────────────────────────────┘
```

---

## 📦 **DEPENDENCIES TO INSTALL**

### **Backend (requirements.txt):**
```
# Existing
fastapi
sqlalchemy
psycopg2-binary
pydantic
python-jose[cryptography]
passlib[bcrypt]
python-multipart

# NEW - Add these
celery==5.3.4
redis==5.0.1
flower==2.0.1  # Celery monitoring
playwright==1.40.0  # For scraping (optional)
selenium==4.15.2  # Alternative scraper
beautifulsoup4==4.12.2
requests==2.31.0

# AI
openai==1.3.5
anthropic==0.7.0  # Alternative to OpenAI

# Email
imapclient==2.3.1
email-validator==2.1.0

# Data Enrichment
hunter==2.1.0  # Email finder
clearbit==0.1.7  # Data enrichment

# Google APIs
google-api-python-client==2.108.0
googlemaps==4.10.0

# Utilities
python-dotenv==1.0.0
celery-beat==2.5.0
```

### **Frontend (package.json):**
```json
{
  "dependencies": {
    "@tanstack/react-query": "^5.8.4",  // For data fetching
    "socket.io-client": "^4.5.4",  // For real-time updates
    "react-select": "^5.8.0",  // Better dropdowns
    "react-tagsinput": "^3.20.3",  // Tag input
    "@react-google-maps/api": "^2.19.2"  // Google Places
  }
}
```

---

## 🔐 **ENVIRONMENT VARIABLES NEEDED**

Add to `.env`:
```env
# Redis
REDIS_URL=redis://localhost:6379/0

# Celery
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0

# OpenAI
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4-turbo-preview

# Email Enrichment
HUNTER_API_KEY=...
CLEARBIT_API_KEY=...

# Google APIs
GOOGLE_PLACES_API_KEY=...
GOOGLE_MAPS_API_KEY=...

# LinkedIn (if using API)
LINKEDIN_CLIENT_ID=...
LINKEDIN_CLIENT_SECRET=...

# Default SMTP (fallback)
DEFAULT_SMTP_HOST=smtp.gmail.com
DEFAULT_SMTP_PORT=587
DEFAULT_SMTP_USER=...
DEFAULT_SMTP_PASSWORD=...
```

---

## 📊 **PROGRESS TRACKING**

### **Week 1: Foundation** ⏳
- [ ] Celery + Redis setup
- [ ] Settings page backend
- [ ] Settings page frontend
- [ ] Email service enhancement

### **Week 2-3: Lead Scraping** ⏳
- [ ] Google Places API
- [ ] Data enrichment
- [ ] Celery scraping tasks
- [ ] LinkedIn/Facebook APIs

### **Week 4-5: AI Integration** ⏳
- [ ] OpenAI setup
- [ ] Email generation
- [ ] Response analysis
- [ ] Auto-reply

### **Week 6-7: Email Automation** ⏳
- [ ] Celery email workers
- [ ] Scheduled sending
- [ ] IMAP polling
- [ ] Follow-up automation

### **Week 8: Target Market** ⏳
- [ ] Target market model
- [ ] API endpoints
- [ ] Frontend integration
- [ ] Saved targets feature

---

## 🎯 **SUCCESS CRITERIA**

### **By End of Week 8:**

**Lead Scraping:**
- ✅ User can generate leads from Google Places
- ✅ Leads are enriched with emails
- ✅ Process runs async (doesn't block UI)
- ✅ Progress is visible to user

**AI Integration:**
- ✅ User can generate emails with AI
- ✅ System analyzes responses automatically
- ✅ Auto-replies to interested leads
- ✅ Meeting requests are detected

**Email Automation:**
- ✅ Campaigns send in batches
- ✅ Follow-ups send automatically
- ✅ Responses are tracked
- ✅ Email opens/clicks are logged

**Settings:**
- ✅ User can configure SMTP
- ✅ Test email works
- ✅ Profile settings save

**Target Market:**
- ✅ User can save target markets
- ✅ Quick load saved targets
- ✅ Industry/location autocomplete works

---

## 🚀 **LET'S START!**

**First Task: Celery + Redis Setup**

Ready to begin? I'll start with:
1. Celery configuration
2. Redis setup
3. Basic task structure
4. Testing

Shall I proceed?

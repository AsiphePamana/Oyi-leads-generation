# 🔧 Environment Variables Setup Guide

## ✅ **UPDATED: .env.example is now complete!**

All missing variables have been added to `.env.example`. Now you need to update your actual `.env` file.

---

## 📝 **Quick Update Steps:**

### **1. Add Missing AI Configuration**

Add these to your `.env` file:

```bash
# AI Model Settings
OPENAI_MODEL=gpt-3.5-turbo
OPENAI_MAX_TOKENS=2000
OPENAI_TEMPERATURE=0.7

# AI Features (Enable/Disable)
AI_EMAIL_GENERATION_ENABLED=true
AI_RESPONSE_ANALYSIS_ENABLED=true
AI_LEAD_SCORING_ENABLED=true

# AI Rate Limiting
AI_REQUESTS_PER_MINUTE=60
AI_REQUESTS_PER_HOUR=1000
AI_REQUESTS_PER_DAY=10000
```

### **2. Add Calendly Configuration**

```bash
# Meeting Scheduling (Calendly)
CALENDLY_API_KEY=
CALENDLY_USER_URI=
CALENDLY_WEBHOOK_SECRET=
CALENDLY_EVENT_TYPE_URI=
```

**Note:** Leave empty for now. Fill in when you set up Calendly (see `CALENDLY_SETUP_GUIDE.md`)

### **3. Add Scraping Configuration**

```bash
# Lead Scraping
SCRAPING_ENABLED=true
GOOGLE_MAPS_API_KEY=
LINKEDIN_API_KEY=
FACEBOOK_API_KEY=

# Scraping Rate Limits
SCRAPING_REQUESTS_PER_MINUTE=30
SCRAPING_REQUESTS_PER_HOUR=500
SCRAPING_REQUESTS_PER_DAY=2000
```

### **4. Add Application Settings**

```bash
# Application
DEBUG=true
ENVIRONMENT=development
APP_NAME=Oyi Lead Generator
APP_VERSION=1.0.0
CORS_ORIGINS=http://localhost:3000,http://localhost:8000
```

---

## 🎯 **Complete .env Template**

Here's what your complete `.env` file should look like:

```bash
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/oyi_db

# Security
SECRET_KEY=your-super-secret-key-min-32-chars
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Redis
REDIS_URL=redis://localhost:6379/0

# Email (SMTP)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
SMTP_USE_TLS=true
SMTP_USE_SSL=false
EMAIL_FROM_NAME=Oyi Lead Generator
EMAIL_FROM_ADDRESS=your-email@gmail.com
EMAIL_REPLY_TO=your-email@gmail.com
EMAIL_RATE_LIMIT_PER_MINUTE=30
EMAIL_RATE_LIMIT_PER_HOUR=500
EMAIL_RATE_LIMIT_PER_DAY=2000
EMAIL_TRACKING_DOMAIN=localhost:8000
EMAIL_TRACKING_ENABLED=true

# AI (OpenAI)
OPENAI_API_KEY=sk-your-actual-api-key
OPENAI_MODEL=gpt-3.5-turbo
OPENAI_MAX_TOKENS=2000
OPENAI_TEMPERATURE=0.7
AI_EMAIL_GENERATION_ENABLED=true
AI_RESPONSE_ANALYSIS_ENABLED=true
AI_LEAD_SCORING_ENABLED=true
AI_REQUESTS_PER_MINUTE=60
AI_REQUESTS_PER_HOUR=1000
AI_REQUESTS_PER_DAY=10000

# Calendly (Optional - add when ready)
CALENDLY_API_KEY=
CALENDLY_USER_URI=
CALENDLY_WEBHOOK_SECRET=
CALENDLY_EVENT_TYPE_URI=

# Scraping (Hunter.io & Apify)
SCRAPING_ENABLED=true
APIFY_API_KEY=
APIFY_GOOGLE_MAPS_ACTOR_ID=compass/crawler-google-places
APIFY_LINKEDIN_ACTOR_ID=apify/linkedin-profile-scraper
HUNTER_IO_API_KEY=
SCRAPING_REQUESTS_PER_MINUTE=30
SCRAPING_REQUESTS_PER_HOUR=500
SCRAPING_REQUESTS_PER_DAY=2000

# Application
DEBUG=true
ENVIRONMENT=development
APP_NAME=Oyi Lead Generator
APP_VERSION=1.0.0
CORS_ORIGINS=http://localhost:3000,http://localhost:8000
```

---

## 🔍 **What Each Variable Does:**

### **AI Configuration:**
- `OPENAI_MODEL` - Which GPT model to use (gpt-3.5-turbo is cheaper, gpt-4 is better)
- `OPENAI_MAX_TOKENS` - Maximum response length (2000 is good for emails)
- `OPENAI_TEMPERATURE` - Creativity (0.7 is balanced, 0.0 is deterministic, 1.0 is creative)
- `AI_*_ENABLED` - Toggle AI features on/off
- `AI_REQUESTS_PER_*` - Rate limits to prevent API abuse

### **Calendly:**
- `CALENDLY_API_KEY` - Your Calendly API token
- `CALENDLY_USER_URI` - Your Calendly user URI
- `CALENDLY_WEBHOOK_SECRET` - Secret for webhook verification
- `CALENDLY_EVENT_TYPE_URI` - Default meeting type

### **Scraping:**
- `SCRAPING_ENABLED` - Enable/disable lead scraping
- `GOOGLE_MAPS_API_KEY` - For Google Maps business scraping
- `*_REQUESTS_PER_*` - Rate limits for scraping

---

## ⚙️ **Recommended Settings:**

### **Development:**
```bash
DEBUG=true
ENVIRONMENT=development
OPENAI_MODEL=gpt-3.5-turbo  # Cheaper for testing
AI_REQUESTS_PER_MINUTE=60
```

### **Production:**
```bash
DEBUG=false
ENVIRONMENT=production
OPENAI_MODEL=gpt-4  # Better quality
AI_REQUESTS_PER_MINUTE=30  # Lower to save costs
```

---

## 💰 **Cost Optimization:**

### **OpenAI Costs:**
- **gpt-3.5-turbo:** $0.0015/1K tokens (input), $0.002/1K tokens (output)
- **gpt-4:** $0.03/1K tokens (input), $0.06/1K tokens (output)

**Recommendation:** Start with `gpt-3.5-turbo`, upgrade to `gpt-4` when needed.

### **Rate Limits:**
Adjust based on your usage:
- **Low usage:** 30/min, 500/hour, 5000/day
- **Medium usage:** 60/min, 1000/hour, 10000/day
- **High usage:** 100/min, 2000/hour, 20000/day

---

## ✅ **Verification:**

After updating your `.env`, restart the backend:

```bash
# Stop backend
Ctrl+C

# Restart
uvicorn app.main:app --reload
```

Check if variables are loaded:
```bash
# Test AI configuration
curl http://localhost:8000/api/v1/ai/status

# Test Calendly (if configured)
curl http://localhost:8000/api/v1/meetings/status
```

---

## 🚨 **Important Notes:**

1. **Never commit `.env` to git** - It contains secrets!
2. **Use `.env.example`** - For documentation only
3. **Restart backend** - After changing `.env`
4. **Production secrets** - Use environment variables or secrets manager
5. **API keys** - Keep them secure and rotate regularly

---

## 📚 **Related Guides:**

- `CALENDLY_SETUP_GUIDE.md` - How to get Calendly API keys
- `PHASE_4_AI_INTEGRATION_COMPLETE.md` - AI features documentation
- `.env.example` - Complete example file

---

**Your `.env.example` file is now complete with all 40+ configuration variables!** ✅

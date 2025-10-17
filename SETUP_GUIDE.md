# 🚀 Complete Setup Guide

## Step 1: Configure Environment Variables

Edit your `.env` file with your API keys:

```bash
nano .env
```

### **Required API Keys:**

#### **1. Google Places API (for lead scraping)**
- Get key: https://console.cloud.google.com/apis/credentials
- Enable: Places API, Maps JavaScript API
- Add to .env:
```bash
GOOGLE_PLACES_API_KEY=your_key_here
GOOGLE_PLACES_ENABLED=true
```

#### **2. OpenAI API (for AI email generation)**
- Get key: https://platform.openai.com/api-keys
- Add to .env:
```bash
OPENAI_API_KEY=sk-your-key-here
OPENAI_MODEL=gpt-4  # or gpt-3.5-turbo
```

#### **3. Hunter.io API (for email enrichment)**
- Get key: https://hunter.io/api-keys
- Add to .env:
```bash
HUNTER_IO_API_KEY=your_key_here
```

#### **4. Calendly API (for meeting scheduling)**
- Get keys: https://calendly.com/integrations/api_webhooks
- Add to .env:
```bash
CALENDLY_API_KEY=your_key_here
CALENDLY_USER_URI=https://api.calendly.com/users/YOUR_ID
CALENDLY_EVENT_TYPE_URI=https://api.calendly.com/event_types/YOUR_TYPE
```

#### **5. Email Configuration (SMTP)**
For Gmail:
```bash
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password  # Get from Google Account settings
SMTP_USE_TLS=true
```

#### **6. Database & Redis**
```bash
DATABASE_URL=postgresql://user:password@localhost:5432/oyi_db
REDIS_URL=redis://localhost:6379/0
```

---

## Step 2: Run Database Migrations

```bash
# Activate virtual environment
source venv/bin/activate

# Run migrations
alembic upgrade head
```

---

## Step 3: Start All Services

```bash
# Start backend services
./start_all.sh

# Check status
./check_status.sh
```

---

## Step 4: Set Up Frontend

### **Option A: If frontend exists**

```bash
cd ../Oyi-frontend
npm install
npm run dev
```

### **Option B: Create new frontend**

```bash
cd ..
npx create-next-app@latest Oyi-frontend --typescript --tailwind --app
cd Oyi-frontend
npm install axios @tanstack/react-query lucide-react
npm run dev
```

---

## 🧪 Test the Platform

### **1. Test Backend API**
```bash
curl http://localhost:8000/health
```

### **2. Open API Documentation**
http://localhost:8000/docs

### **3. Test Automation**
- Create a campaign
- Scrape leads
- Generate AI emails
- Send emails
- Monitor in Flower: http://localhost:5555

---

## 📊 Service URLs

- **Backend API:** http://localhost:8000
- **API Docs:** http://localhost:8000/docs
- **Flower (Tasks):** http://localhost:5555
- **Frontend:** http://localhost:3000

---

## 🔧 Troubleshooting

### **If migrations fail:**
```bash
# Check database connection
psql -h localhost -U your_user -d oyi_db

# Reset migrations (CAUTION: deletes data)
alembic downgrade base
alembic upgrade head
```

### **If services won't start:**
```bash
# Stop all
./stop_all.sh

# Check logs
cat "logs/FastAPI Backend.log"
cat "logs/Celery Worker.log"

# Restart
./start_all.sh
```

---

## ✅ Verification Checklist

- [ ] .env file configured with all API keys
- [ ] Database migrations completed
- [ ] Backend running on port 8000
- [ ] Celery worker running
- [ ] Celery beat running
- [ ] Flower running on port 5555
- [ ] Redis running
- [ ] PostgreSQL running
- [ ] Frontend running on port 3000
- [ ] Can access API docs at /docs
- [ ] Can create test campaign

---

**Once all steps are complete, your platform is ready!** 🎉

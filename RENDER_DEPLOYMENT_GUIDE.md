# 🚀 RENDER DEPLOYMENT GUIDE - OYI LEAD GENERATOR

Complete step-by-step guide to deploy OYI to Render.com

---

## 📋 PRE-DEPLOYMENT CHECKLIST

### **Required:**
- [x] Code in GitHub repository
- [x] Render.com account (free tier available)
- [x] Docker files ready
- [ ] Environment variables prepared
- [ ] Domain name (optional, can use Render subdomain)

### **Cost Estimate:**
```
PostgreSQL Starter: $7/month
Redis Starter: FREE
Backend Web Service: $7/month
Frontend Web Service: $7/month
Celery Worker: $7/month
Celery Beat: $7/month

Total: ~$35/month (can optimize to ~$21 with fewer workers)
```

---

## 🎯 DEPLOYMENT STEPS

### **STEP 1: Prepare GitHub Repository**

1. **Push code to GitHub:**
```bash
cd /home/asiphepamana/Documents/Development/Oyi\ Lead\ Generation/Oyi-backend/Oyi-leads-generation

# Initialize git (if not already)
git init
git add .
git commit -m "Initial commit - Ready for Render deployment"

# Add remote and push
git remote add origin https://github.com/YOUR_USERNAME/oyi-lead-generator.git
git branch -M main
git push -u origin main
```

2. **Verify files are committed:**
   - ✅ `Dockerfile`
   - ✅ `requirements.txt`
   - ✅ `render.yaml`
   - ✅ `frontend/Dockerfile`
   - ✅ `frontend/nginx.conf`

---

### **STEP 2: Create Render Account & Services**

#### **2.1: Sign Up for Render**
1. Go to: https://render.com
2. Sign up with GitHub account
3. Authorize Render to access your repositories

#### **2.2: Deploy Using Blueprint (Easiest Method)**

**Option A: One-Click Blueprint Deployment** ⭐ RECOMMENDED

1. In Render Dashboard, click **"New +"** → **"Blueprint"**
2. Connect your GitHub repository
3. Render will detect `render.yaml` automatically
4. Click **"Apply"**
5. Render will create all services automatically:
   - PostgreSQL Database
   - Redis Cache
   - Backend API
   - Celery Worker
   - Celery Beat
   - Frontend

**Option B: Manual Service Creation**

If blueprint doesn't work, create services individually:

---

### **STEP 3: Create Database (PostgreSQL)**

1. **Click "New +"** → **"PostgreSQL"**
2. **Configure:**
   - Name: `oyi-postgres`
   - Database: `oyi_leads`
   - User: `oyi_user`
   - Region: `Oregon` (or closest to you)
   - Plan: `Starter` ($7/month)
3. **Click "Create Database"**
4. **Wait for provisioning** (~2 minutes)
5. **Copy Internal Database URL** (starts with `postgresql://`)

---

### **STEP 4: Create Redis**

1. **Click "New +"** → **"Redis"**
2. **Configure:**
   - Name: `oyi-redis`
   - Region: `Oregon`
   - Plan: `Free` or `Starter`
3. **Click "Create Redis"**
4. **Copy Internal Redis URL** (starts with `redis://`)

---

### **STEP 5: Deploy Backend API**

1. **Click "New +"** → **"Web Service"**
2. **Connect Repository:** Select your GitHub repo
3. **Configure:**
   - Name: `oyi-backend`
   - Environment: `Docker`
   - Region: `Oregon`
   - Branch: `main`
   - Dockerfile Path: `./Dockerfile`
   - Docker Build Context: `.`
   - Plan: `Starter` ($7/month)

4. **Add Environment Variables:**

Click **"Advanced"** → **"Add Environment Variable"**

```bash
# Database
DATABASE_URL=<paste PostgreSQL Internal URL>

# Redis
REDIS_URL=<paste Redis Internal URL>

# Security
SECRET_KEY=<generate with: openssl rand -hex 32>
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Environment
ENVIRONMENT=production
DEBUG=false

# CORS (update after frontend deployed)
ALLOWED_ORIGINS=https://oyi-frontend.onrender.com

# Email Tracking
EMAIL_TRACKING_DOMAIN=oyi-backend.onrender.com
EMAIL_TRACKING_ENABLED=true
```

5. **Set Health Check:**
   - Path: `/health`

6. **Click "Create Web Service"**

7. **Wait for deployment** (~5-10 minutes)

8. **Note your backend URL:** `https://oyi-backend.onrender.com`

---

### **STEP 6: Deploy Celery Worker**

1. **Click "New +"** → **"Background Worker"**
2. **Connect Repository**
3. **Configure:**
   - Name: `oyi-celery-worker`
   - Environment: `Docker`
   - Region: `Oregon`
   - Branch: `main`
   - Dockerfile Path: `./Dockerfile`
   - Docker Command: 
     ```
     celery -A app.core.celery_app worker --loglevel=info -Q campaigns,email,scraping,celery
     ```

4. **Add Environment Variables:** (Same as backend)
   - DATABASE_URL
   - REDIS_URL
   - SECRET_KEY
   - ENVIRONMENT=production

5. **Click "Create Background Worker"**

---

### **STEP 7: Deploy Celery Beat (Scheduler)**

1. **Click "New +"** → **"Background Worker"**
2. **Connect Repository**
3. **Configure:**
   - Name: `oyi-celery-beat`
   - Environment: `Docker`
   - Dockerfile Path: `./Dockerfile`
   - Docker Command:
     ```
     celery -A app.core.celery_app beat --loglevel=info
     ```

4. **Add Environment Variables:** (Same as backend)

5. **Click "Create Background Worker"**

---

### **STEP 8: Deploy Frontend**

1. **Click "New +"** → **"Web Service"**
2. **Connect Repository**
3. **Configure:**
   - Name: `oyi-frontend`
   - Environment: `Docker`
   - Region: `Oregon`
   - Root Directory: `frontend`
   - Dockerfile Path: `./frontend/Dockerfile`
   - Plan: `Starter`

4. **Add Environment Variables:**
```bash
VITE_API_URL=https://oyi-backend.onrender.com/api/v1
VITE_APP_NAME=OYI Lead Generator
NODE_ENV=production
```

5. **Click "Create Web Service"**

6. **Wait for deployment** (~5-10 minutes)

7. **Note your frontend URL:** `https://oyi-frontend.onrender.com`

---

### **STEP 9: Update CORS Settings**

1. Go back to **Backend Service** settings
2. Update **ALLOWED_ORIGINS** environment variable:
```bash
ALLOWED_ORIGINS=https://oyi-frontend.onrender.com,https://yourdomain.com
```
3. **Redeploy backend**

---

### **STEP 10: Run Database Migrations**

**Method 1: Via Render Shell**
1. Go to Backend service
2. Click **"Shell"** tab
3. Run:
```bash
alembic upgrade head
```

**Method 2: Add to Dockerfile** (Already configured)
The migrations run automatically on startup.

---

### **STEP 11: Create Super Admin User**

1. Open Backend Shell
2. Run:
```bash
python -c "
from app.core.database import SessionLocal
from app.models.user import User
from app.core.security import get_password_hash

db = SessionLocal()

admin = User(
    email='admin@oyi.com',
    hashed_password=get_password_hash('Admin@123'),
    first_name='Admin',
    last_name='User',
    role='super_admin',
    is_active=True
)

db.add(admin)
db.commit()
print('Super admin created!')
db.close()
"
```

---

## 🌐 CUSTOM DOMAIN & SSL

### **Step 1: Add Custom Domain**

1. **In Frontend Service:**
   - Go to **"Settings"** → **"Custom Domain"**
   - Click **"Add Custom Domain"**
   - Enter: `app.yourdomain.com`
   - Follow DNS instructions

2. **In Backend Service:**
   - Add: `api.yourdomain.com`

### **Step 2: Configure DNS**

Add these records to your domain registrar:

```
Type: CNAME
Name: app
Value: oyi-frontend.onrender.com
TTL: 3600

Type: CNAME
Name: api
Value: oyi-backend.onrender.com
TTL: 3600
```

### **Step 3: SSL Certificate**

Render automatically provisions SSL certificates via Let's Encrypt.
Wait 5-10 minutes after DNS propagation.

### **Step 4: Update Environment Variables**

Update backend ALLOWED_ORIGINS:
```bash
ALLOWED_ORIGINS=https://app.yourdomain.com,https://api.yourdomain.com
```

Update frontend VITE_API_URL:
```bash
VITE_API_URL=https://api.yourdomain.com/api/v1
```

---

## 📊 MONITORING & LOGS

### **View Logs:**

1. **Backend Logs:**
   - Go to Backend service → **"Logs"** tab
   - Real-time streaming

2. **Celery Worker Logs:**
   - Go to Worker service → **"Logs"** tab

3. **Frontend Logs:**
   - Go to Frontend service → **"Logs"** tab

### **Set Up Monitoring:**

**Option 1: Render Built-in Metrics**
- CPU usage
- Memory usage
- Request count
- Response time

**Option 2: External Monitoring** (Recommended)

1. **Sentry (Error Tracking):**
```bash
pip install sentry-sdk
```

Add to backend .env:
```bash
SENTRY_DSN=https://xxxxx@sentry.io/xxxxx
```

2. **Better Uptime (Uptime Monitoring):**
- https://betteruptime.com (free tier)
- Monitor: https://oyi-frontend.onrender.com
- Monitor: https://oyi-backend.onrender.com/health

3. **Datadog (Advanced):**
- Full APM and logging
- Free tier available

---

## 🔧 POST-DEPLOYMENT TASKS

### **1. Test All Features:**

```bash
# Test backend health
curl https://oyi-backend.onrender.com/health

# Test frontend
curl https://oyi-frontend.onrender.com/health

# Test database connection
curl https://oyi-backend.onrender.com/api/v1/users
```

### **2. Configure Email Settings:**

1. Log in as super admin
2. Go to Settings → Email Configuration
3. Add SMTP settings:
   - Host: mail.sics.co.za
   - Port: 587
   - Username: billy@sics.co.za
   - Password: (your password)
4. Test connection

### **3. Create Test Campaign:**

1. Add test leads
2. Create email template
3. Create campaign
4. Send test email
5. Verify real-time polling works

### **4. Set Up Backups:**

Render automatically backs up PostgreSQL databases daily.

**Manual backup:**
```bash
# In backend shell
pg_dump $DATABASE_URL > backup.sql
```

---

## ⚡ PERFORMANCE OPTIMIZATION

### **1. Upgrade Plans as Needed:**

```
Traffic < 1000 users/day: Starter plans OK
Traffic > 1000 users/day: Upgrade to Standard
Traffic > 10000 users/day: Upgrade to Pro
```

### **2. Enable CDN:**

1. Add Cloudflare in front of Render
2. Cache static assets
3. DDoS protection

### **3. Database Optimization:**

- Create indexes on frequently queried fields
- Enable connection pooling
- Use read replicas for reporting

---

## 🐛 TROUBLESHOOTING

### **Issue: Backend won't start**

**Solution:**
1. Check logs for errors
2. Verify DATABASE_URL is correct
3. Verify all environment variables are set
4. Check health endpoint: `/health`

### **Issue: Database connection failed**

**Solution:**
1. Verify DATABASE_URL format
2. Check PostgreSQL service is running
3. Verify internal connection string
4. Run migrations: `alembic upgrade head`

### **Issue: Celery worker not processing tasks**

**Solution:**
1. Check REDIS_URL is correct
2. Verify worker is running
3. Check worker logs
4. Test Redis connection

### **Issue: Frontend can't reach backend**

**Solution:**
1. Verify VITE_API_URL is correct
2. Check CORS settings in backend
3. Verify backend is accessible
4. Check network tab in browser DevTools

### **Issue: SSL certificate not provisioning**

**Solution:**
1. Verify DNS records are correct
2. Wait 10-15 minutes for propagation
3. Check custom domain settings
4. Contact Render support if needed

---

## 💰 COST OPTIMIZATION

### **Reduce to ~$21/month:**

1. **Use Free Redis:** ✅ Free tier
2. **Combine Workers:** Run Celery worker + beat in one service
3. **Use Render's Free tier for staging**

### **Scale Configurations:**

**Minimal ($14/month):**
- PostgreSQL: $7
- Backend: $7
- Frontend: Free tier
- Combined Celery worker: Free tier (sleeps when inactive)

**Production ($35/month):**
- PostgreSQL: $7
- Redis: Free or $7
- Backend: $7
- Frontend: $7
- Celery Worker: $7
- Celery Beat: $7

**Enterprise ($100+/month):**
- Upgrade all to Standard plans
- Add monitoring
- Add CDN
- Add backups

---

## ✅ DEPLOYMENT CHECKLIST

### **Pre-Deployment:**
- [ ] Code pushed to GitHub
- [ ] Docker files tested locally
- [ ] Environment variables prepared
- [ ] Database schema ready

### **Render Setup:**
- [ ] PostgreSQL created
- [ ] Redis created
- [ ] Backend deployed
- [ ] Celery worker deployed
- [ ] Celery beat deployed
- [ ] Frontend deployed

### **Configuration:**
- [ ] Environment variables set
- [ ] Database migrations run
- [ ] Super admin created
- [ ] CORS configured
- [ ] Health checks passing

### **Custom Domain:**
- [ ] Domain purchased
- [ ] DNS configured
- [ ] SSL certificate active
- [ ] URLs updated in configs

### **Testing:**
- [ ] Backend health check works
- [ ] Frontend loads
- [ ] Login works
- [ ] Campaign creation works
- [ ] Email sending works
- [ ] Real-time polling works

### **Monitoring:**
- [ ] Logs accessible
- [ ] Uptime monitoring set up
- [ ] Error tracking configured
- [ ] Alerts configured

---

## 🎉 SUCCESS CRITERIA

Your deployment is successful when:

✅ Frontend loads at your URL
✅ Users can register/login
✅ Campaigns can be created
✅ Emails are sent successfully
✅ Real-time polling updates work
✅ Analytics show data
✅ Health checks return 200 OK
✅ No errors in logs
✅ SSL certificate is active
✅ Custom domain works

---

## 📞 SUPPORT

**Render Support:**
- Docs: https://render.com/docs
- Community: https://community.render.com
- Email: support@render.com

**OYI Support:**
- Check logs first
- Review troubleshooting section
- Test locally to isolate issue

---

## 🚀 NEXT STEPS AFTER DEPLOYMENT

1. **Monitor for 24 hours** - Watch for errors
2. **Beta test with users** - Gather feedback
3. **Optimize performance** - Based on metrics
4. **Add features** - Based on feedback
5. **Scale as needed** - Upgrade plans when traffic grows

---

**Estimated Total Time:** 2-4 hours
**Difficulty:** Medium
**Cost:** $14-35/month

**Your OYI Lead Generator will be live at:**
- Frontend: `https://oyi-frontend.onrender.com` or `https://app.yourdomain.com`
- Backend: `https://oyi-backend.onrender.com` or `https://api.yourdomain.com`

**🎉 READY TO DEPLOY!** 🚀

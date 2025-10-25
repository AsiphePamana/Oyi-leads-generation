# 🚀 RENDER DEPLOYMENT - QUICK START

Deploy OYI Lead Generator to Render in 30 minutes!

---

## ⚡ FASTEST PATH TO DEPLOYMENT

### **Prerequisites (5 minutes):**
1. ✅ GitHub account
2. ✅ Render.com account (free signup)
3. ✅ Code ready (you have this!)

---

## 🎯 DEPLOYMENT STEPS

### **STEP 1: Run Preparation Script (2 minutes)**

```bash
cd /home/asiphepamana/Documents/Development/Oyi\ Lead\ Generation/Oyi-backend/Oyi-leads-generation
./deploy-to-render.sh
```

This will:
- ✅ Check all required files
- ✅ Generate SECRET_KEY
- ✅ Create .gitignore
- ✅ Prepare for git commit

**Save the SECRET_KEY shown!** You'll need it.

---

### **STEP 2: Push to GitHub (3 minutes)**

```bash
# Create new repo on GitHub first: https://github.com/new
# Name it: oyi-lead-generator

# Then push:
git remote add origin https://github.com/YOUR_USERNAME/oyi-lead-generator.git
git branch -M main
git push -u origin main
```

---

### **STEP 3: Deploy on Render (5 minutes)**

1. **Go to:** https://render.com/dashboard
2. **Click:** "New +" → "Blueprint"
3. **Connect:** Your GitHub repository
4. **Select:** `oyi-lead-generator`
5. **Render detects** `render.yaml` automatically
6. **Click:** "Apply"

Render will create:
- ✅ PostgreSQL Database ($7/month)
- ✅ Redis Cache (FREE)
- ✅ Backend API ($7/month)
- ✅ Celery Worker ($7/month)
- ✅ Celery Beat ($7/month)
- ✅ Frontend ($7/month)

**Total Cost:** ~$35/month

---

### **STEP 4: Add Environment Variables (5 minutes)**

**Backend Service:**
1. Go to Backend service → **Environment**
2. Add these variables:

```bash
SECRET_KEY=<paste the key from step 1>
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
ENVIRONMENT=production
DEBUG=false
ALLOWED_ORIGINS=https://oyi-frontend.onrender.com
EMAIL_TRACKING_DOMAIN=oyi-backend.onrender.com
EMAIL_TRACKING_ENABLED=true
```

**Frontend Service:**
1. Go to Frontend service → **Environment**
2. Add these variables:

```bash
VITE_API_URL=https://oyi-backend.onrender.com/api/v1
VITE_APP_NAME=OYI Lead Generator
NODE_ENV=production
```

**Click "Save Changes"** on both services.

---

### **STEP 5: Wait for Deployment (10 minutes)**

Watch the logs:
- ✅ PostgreSQL: ~2 minutes
- ✅ Redis: ~1 minute
- ✅ Backend: ~5-8 minutes (Docker build)
- ✅ Workers: ~5-8 minutes
- ✅ Frontend: ~5-8 minutes

All services will show "Live" when ready.

---

### **STEP 6: Create Super Admin (2 minutes)**

1. Go to **Backend service**
2. Click **"Shell"** tab
3. Run this command:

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
print('✅ Super admin created!')
db.close()
"
```

---

### **STEP 7: Test Your Deployment (3 minutes)**

1. **Open Frontend:** `https://oyi-frontend.onrender.com`
2. **Login:**
   - Email: `admin@oyi.com`
   - Password: `Admin@123`
3. **Test Features:**
   - ✅ Dashboard loads
   - ✅ Can create organization
   - ✅ Can add leads
   - ✅ Can create templates
   - ✅ Can create campaigns

---

## ✅ SUCCESS CHECKLIST

After deployment, verify:

- [ ] Frontend loads at `https://oyi-frontend.onrender.com`
- [ ] Backend health check: `https://oyi-backend.onrender.com/health`
- [ ] Can login with super admin
- [ ] Dashboard shows
- [ ] Can create organization
- [ ] Can add lead
- [ ] Can create email template
- [ ] Can create campaign
- [ ] No errors in browser console

---

## 🌐 YOUR LIVE URLs

After deployment:

- **Frontend:** `https://oyi-frontend.onrender.com`
- **Backend API:** `https://oyi-backend.onrender.com`
- **API Docs:** `https://oyi-backend.onrender.com/docs`
- **Health Check:** `https://oyi-backend.onrender.com/health`

---

## 🎨 OPTIONAL: Custom Domain (Later)

Want your own domain? (e.g., `app.yourdomain.com`)

1. Buy domain (Namecheap, Google Domains, etc.)
2. In Render Dashboard → Custom Domains
3. Add: `app.yourdomain.com` (Frontend)
4. Add: `api.yourdomain.com` (Backend)
5. Update DNS records (Render provides instructions)
6. Update environment variables
7. SSL certificate auto-provisions

**Time:** 15-30 minutes  
**Cost:** ~$10-15/year for domain

---

## 💰 COST BREAKDOWN

### **Minimum Viable ($14/month):**
- PostgreSQL Starter: $7
- Backend Starter: $7
- Frontend: Free tier (with sleep)
- Redis: Free
- Workers: Free tier (with sleep)

### **Recommended Production ($35/month):**
- PostgreSQL Starter: $7
- Redis Starter: Free
- Backend Starter: $7
- Frontend Starter: $7
- Celery Worker: $7
- Celery Beat: $7

### **Scale Up (as needed):**
- Standard plans: $25/month each
- Upgrade when:
  - Traffic > 1000 users/day
  - Need more CPU/RAM
  - Need dedicated resources

---

## 🐛 TROUBLESHOOTING

### **Backend won't start:**
```bash
# Check logs in Render Dashboard
# Common issues:
# 1. DATABASE_URL not set
# 2. REDIS_URL not set
# 3. SECRET_KEY not set
```

### **Frontend can't reach backend:**
```bash
# Check:
# 1. VITE_API_URL is correct
# 2. CORS settings in backend
# 3. Backend is "Live"
```

### **Database connection failed:**
```bash
# Verify:
# 1. PostgreSQL is "Live"
# 2. DATABASE_URL is internal connection string
# 3. Wait for full provisioning
```

### **Deployment stuck:**
- Check build logs for errors
- Verify Dockerfile is correct
- Try manual redeploy
- Contact Render support (excellent!)

---

## 📚 DETAILED GUIDES

For more details, see:
- **`RENDER_DEPLOYMENT_GUIDE.md`** - Complete step-by-step
- **`COMPREHENSIVE_STATUS_OCT25.md`** - Current system status
- **`render.yaml`** - Blueprint configuration

---

## 🎯 NEXT STEPS AFTER DEPLOYMENT

1. **Configure Email (SMTP):**
   - Login → Settings → Email Configuration
   - Add SMTP details
   - Test connection

2. **Create Test Campaign:**
   - Add test leads
   - Create template
   - Send campaign
   - Verify real-time polling

3. **Invite Team Members:**
   - Create organization
   - Invite users
   - Assign roles

4. **Monitor Performance:**
   - Watch Render metrics
   - Check logs for errors
   - Set up uptime monitoring

5. **Plan Scaling:**
   - Monitor user growth
   - Upgrade plans as needed
   - Add monitoring tools

---

## ⏱️ TIMELINE SUMMARY

| Task | Time |
|------|------|
| Preparation | 5 min |
| GitHub push | 3 min |
| Render setup | 5 min |
| Environment vars | 5 min |
| Build & deploy | 10 min |
| Create admin | 2 min |
| Testing | 3 min |
| **TOTAL** | **30-35 min** |

---

## 🎉 YOU'RE DONE!

Your OYI Lead Generator is now:
- ✅ Deployed to production
- ✅ Running on Render
- ✅ Accessible worldwide
- ✅ SSL secured (HTTPS)
- ✅ Auto-scaling ready
- ✅ Backed up automatically

**Start generating leads and sending campaigns!** 🚀

---

## 📞 NEED HELP?

**Render Support:**
- Docs: https://render.com/docs
- Community: https://community.render.com
- Status: https://status.render.com

**OYI Documentation:**
- See deployment guide
- Check troubleshooting section
- Review logs for errors

---

**Congratulations! You've successfully deployed OYI Lead Generator to production!** 🎊

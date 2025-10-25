# 🚀 AWS Lightsail Setup Guide for OYI Lead Generator

Complete step-by-step guide to deploy your app on AWS Lightsail.

---

## 📋 Prerequisites

- AWS account (new accounts get 3 months FREE!)
- Credit card for verification (won't be charged during free tier)
- Your GitHub repository

---

## 🎁 Step 1: Create AWS Account (FREE 3 Months!)

1. Go to https://aws.amazon.com/
2. Click **"Create an AWS Account"**
3. Enter email, password, and account name
4. Enter payment information (for verification only)
5. Select **"Basic Support"** (FREE)
6. Complete phone verification

**Cost:** $0 for first 3 months, then $5/month

---

## 🖥️ Step 2: Create Lightsail Instance

1. **Go to Lightsail:**
   - AWS Console → Search "Lightsail" → Click

2. **Create Instance:**
   - Click **"Create instance"**

3. **Instance Location:**
   - Select region closest to your users
   - Recommended: **Oregon** (us-west-2)

4. **Select Platform & Blueprint:**
   - Platform: **Linux/Unix**
   - Blueprint: **OS Only** → **Ubuntu 22.04 LTS**

5. **Optional: Add Launch Script (Skip for now)**

6. **Choose Instance Plan:**
   - Select **$5 USD** plan:
     - 1 GB RAM
     - 1 vCPU
     - 40 GB SSD
     - 2 TB Transfer

7. **Name Your Instance:**
   - Name: `oyi-backend`

8. **Create Instance:**
   - Click **"Create instance"**
   - Wait ~2 minutes for it to start

---

## 🔌 Step 3: Configure Networking

1. **Open Ports (Firewall Rules):**
   - Click your instance → **Networking** tab
   - **Add Rules:**

   ```
   Application      Protocol   Port Range
   HTTP             TCP        80
   HTTPS            TCP        443
   Custom           TCP        8000        (Backend API)
   Custom           TCP        5555        (Flower monitoring - optional)
   SSH              TCP        22          (Already open)
   ```

2. **Create Static IP (Recommended):**
   - Click **"Networking"** → **"Create static IP"**
   - Attach to your instance
   - Name: `oyi-static-ip`
   - Click **"Create"**

---

## 💻 Step 4: Connect to Your Instance

### Option A: Browser-based SSH (Easiest)

1. Go to Lightsail Console
2. Click your instance
3. Click **"Connect using SSH"** button
4. Browser terminal will open

### Option B: SSH Client (Recommended)

1. **Download SSH Key:**
   - Lightsail Console → Account → SSH Keys
   - Download your region's key (e.g., `LightsailDefaultKey-us-west-2.pem`)

2. **Set Permissions:**
   ```bash
   chmod 400 ~/Downloads/LightsailDefaultKey-us-west-2.pem
   ```

3. **Connect:**
   ```bash
   ssh -i ~/Downloads/LightsailDefaultKey-us-west-2.pem ubuntu@YOUR_STATIC_IP
   ```

---

## 🛠️ Step 5: Install Docker & Setup

Once connected via SSH, run these commands:

```bash
# Download setup script
wget https://raw.githubusercontent.com/AsiphePamana/Oyi-leads-generation/main/lightsail-setup.sh

# Make it executable
chmod +x lightsail-setup.sh

# Run setup
./lightsail-setup.sh
```

**What this script does:**
- ✅ Updates system packages
- ✅ Installs Docker
- ✅ Installs Docker Compose
- ✅ Installs Git and useful tools
- ✅ Creates .env template

**After script completes:**
```bash
# Logout and login again for Docker permissions
exit

# Login again
ssh -i ~/path/to/key.pem ubuntu@YOUR_STATIC_IP
```

---

## 📂 Step 6: Clone Your Repository

```bash
# Create app directory
mkdir -p ~/oyi-app
cd ~/oyi-app

# Clone repository
git clone https://github.com/AsiphePamana/Oyi-leads-generation.git .

# Make deploy script executable
chmod +x lightsail-deploy.sh
```

---

## ⚙️ Step 7: Configure Environment Variables

```bash
# Edit .env file
nano .env
```

**Required settings:**
```env
# Database
POSTGRES_DB=oyi_leads
POSTGRES_USER=oyi_user
POSTGRES_PASSWORD=YOUR_SECURE_PASSWORD_HERE

# Redis
REDIS_PASSWORD=YOUR_SECURE_REDIS_PASSWORD

# Security
SECRET_KEY=your-secret-key-minimum-32-characters-long
JWT_SECRET_KEY=another-secure-key-for-jwt-tokens

# URLs (replace YOUR_STATIC_IP with actual IP)
BACKEND_URL=http://YOUR_STATIC_IP:8000
FRONTEND_URL=http://YOUR_STATIC_IP
VITE_API_URL=http://YOUR_STATIC_IP:8000/api/v1
```

**Generate secure passwords:**
```bash
# Generate random password
openssl rand -base64 32
```

**Save and exit:** `Ctrl+X`, then `Y`, then `Enter`

---

## 🚀 Step 8: Deploy Application

```bash
# Run deployment
./lightsail-deploy.sh
```

**This will:**
1. Pull latest code
2. Build Docker images (~5-10 minutes)
3. Start all services
4. Run database migrations
5. Show service status

**Wait for build to complete...**

---

## ✅ Step 9: Verify Deployment

### Check Services Are Running:
```bash
docker-compose ps
```

**Expected output:**
```
NAME                STATUS    PORTS
oyi-backend         running   0.0.0.0:8000->8000/tcp
oyi-frontend        running   0.0.0.0:80->80/tcp
oyi-postgres        running   5432/tcp
oyi-redis           running   6379/tcp
oyi-celery-worker   running
oyi-celery-beat     running
oyi-flower          running   0.0.0.0:5555->5555/tcp
```

### Test Endpoints:
```bash
# Test backend health
curl http://localhost:8000/health

# Test API docs
curl http://localhost:8000/docs
```

### Access From Browser:
```
Frontend:     http://YOUR_STATIC_IP
Backend API:  http://YOUR_STATIC_IP:8000/docs
Flower:       http://YOUR_STATIC_IP:5555
```

---

## 🔍 Step 10: Monitoring & Logs

### View Logs:
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f celery-worker

# Last 100 lines
docker-compose logs --tail=100 backend
```

### System Resources:
```bash
# CPU/Memory usage
htop

# Docker stats
docker stats

# Disk usage
df -h
```

---

## 🔄 Updating Your App

### Deploy Updates:
```bash
cd ~/oyi-app
./lightsail-deploy.sh
```

### Manual Update:
```bash
# Pull latest code
git pull origin main

# Rebuild and restart
docker-compose down
docker-compose up -d --build
```

---

## 🆘 Troubleshooting

### Service Won't Start:
```bash
# Check logs
docker-compose logs backend

# Restart specific service
docker-compose restart backend

# Rebuild service
docker-compose up -d --build backend
```

### Out of Memory:
```bash
# Check memory usage
free -h

# Restart services to free memory
docker-compose restart
```

### Database Issues:
```bash
# Access database
docker-compose exec postgres psql -U oyi_user -d oyi_leads

# Reset database (⚠️ DESTROYS ALL DATA!)
docker-compose down -v
docker-compose up -d
```

### Frontend Not Loading:
```bash
# Check Nginx logs
docker-compose logs frontend

# Rebuild frontend with correct API URL
docker-compose build frontend --build-arg VITE_API_URL=http://YOUR_STATIC_IP:8000/api/v1
docker-compose up -d frontend
```

---

## 💰 Cost Management

### Monitor Billing:
1. AWS Console → Billing Dashboard
2. Set up alerts for > $1 spending

### After Free Tier (3 months):
- **Keep running:** $5/month
- **Upgrade if needed:** $10/month (2GB RAM)
- **Delete if not using:** Instance Settings → Delete

---

## 🔐 Security Best Practices

### 1. Change Default Ports (Optional):
```bash
# Edit docker-compose.yml
nano docker-compose.yml

# Change ports:
# "80:80" → "8080:80"
# "8000:8000" → "8001:8000"
```

### 2. Set Up SSL (Recommended for production):
```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx

# Get certificate (requires domain name)
sudo certbot --nginx -d yourdomain.com
```

### 3. Enable Firewall:
```bash
sudo ufw allow 22
sudo ufw allow 80
sudo ufw allow 443
sudo ufw allow 8000
sudo ufw enable
```

### 4. Regular Updates:
```bash
# Update system weekly
sudo apt update && sudo apt upgrade -y

# Update Docker images monthly
cd ~/oyi-app
docker-compose pull
docker-compose up -d
```

---

## 📚 Useful Commands Cheat Sheet

```bash
# Application Management
./lightsail-deploy.sh              # Deploy/update app
docker-compose ps                   # List services
docker-compose logs -f             # View logs
docker-compose restart             # Restart all
docker-compose down                # Stop all
docker-compose up -d               # Start all

# Individual Services
docker-compose restart backend     # Restart backend
docker-compose logs -f backend     # View backend logs
docker-compose exec backend bash   # Shell into backend

# Database
docker-compose exec postgres psql -U oyi_user -d oyi_leads

# System Monitoring
htop                               # CPU/Memory
docker stats                       # Container stats
df -h                              # Disk usage
free -h                            # Memory usage

# Cleanup
docker system prune -a             # Clean unused images
docker volume prune                # Clean unused volumes
```

---

## 🎯 Next Steps

1. ✅ Test all features of your app
2. ✅ Set up domain name (optional)
3. ✅ Configure SSL certificate
4. ✅ Set up automated backups
5. ✅ Monitor performance for first week
6. ✅ Upgrade if needed after testing

---

## 📞 Support

**Issues?**
- Check logs: `docker-compose logs`
- Review this guide
- Check GitHub issues
- AWS Lightsail docs: https://lightsail.aws.amazon.com/ls/docs

---

**🎉 Congratulations! Your app is now running on AWS Lightsail!**

**Cost:** FREE for 3 months, then $5/month
**Performance:** Handles 10-20 users easily
**Savings:** $843/year vs Render Standard!

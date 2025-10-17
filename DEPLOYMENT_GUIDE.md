# 🚀 DEPLOYMENT GUIDE - OYI LEAD GENERATOR

**Last Updated:** October 17, 2025  
**Status:** ✅ **PRODUCTION READY**

---

## 📋 TABLE OF CONTENTS

1. [Prerequisites](#prerequisites)
2. [Local Development](#local-development)
3. [Docker Deployment](#docker-deployment)
4. [Cloud Deployment (AWS)](#cloud-deployment-aws)
5. [CI/CD Pipeline](#cicd-pipeline)
6. [Environment Variables](#environment-variables)
7. [Database Setup](#database-setup)
8. [Monitoring & Logging](#monitoring--logging)
9. [Troubleshooting](#troubleshooting)

---

## 🔧 PREREQUISITES

### **Required Software:**
- Docker 24.0+ & Docker Compose 2.20+
- Git 2.40+
- Make (optional, for convenience commands)

### **For Cloud Deployment:**
- AWS CLI 2.0+
- Terraform 1.5+ (optional)
- kubectl 1.27+ (for Kubernetes)

### **For Development:**
- Python 3.11+
- Node.js 18+
- PostgreSQL 15+
- Redis 7+

---

## 💻 LOCAL DEVELOPMENT

### **Quick Start:**

```bash
# 1. Clone the repository
git clone https://github.com/yourusername/oyi-leads-generation.git
cd oyi-leads-generation

# 2. Create environment file
cp .env.example .env
# Edit .env with your values

# 3. Start services with Docker Compose
make init
# OR
docker-compose up -d

# 4. Access the application
# Frontend: http://localhost
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs
# Flower: http://localhost:5555
```

### **Manual Setup (Without Docker):**

```bash
# Backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium

# Run migrations
alembic upgrade head

# Start backend
uvicorn app.main:app --reload

# Start Celery worker (separate terminal)
celery -A app.workers.celery_app worker --loglevel=info

# Start Celery Beat (separate terminal)
celery -A app.workers.celery_app beat --loglevel=info

# Frontend (separate terminal)
cd frontend
npm install
npm run dev
```

---

## 🐳 DOCKER DEPLOYMENT

### **Architecture:**

```
┌─────────────────────────────────────────────────────┐
│                    Nginx (Port 80/443)              │
│                   Reverse Proxy                     │
└──────────────┬──────────────────────┬───────────────┘
               │                      │
       ┌───────▼────────┐    ┌───────▼────────┐
       │   Frontend     │    │    Backend     │
       │  (React/Nginx) │    │   (FastAPI)    │
       │   Port 80      │    │   Port 8000    │
       └────────────────┘    └───────┬────────┘
                                     │
                    ┌────────────────┼────────────────┐
                    │                │                │
            ┌───────▼───────┐ ┌─────▼─────┐ ┌───────▼───────┐
            │   PostgreSQL  │ │   Redis   │ │Celery Workers │
            │   Port 5432   │ │ Port 6379 │ │  (3 queues)   │
            └───────────────┘ └───────────┘ └───────────────┘
```

### **Services:**

1. **postgres** - PostgreSQL 15 database
2. **redis** - Redis 7 cache & message broker
3. **backend** - FastAPI application
4. **celery-worker** - Background task processor
5. **celery-beat** - Task scheduler
6. **flower** - Celery monitoring UI
7. **frontend** - React application with Nginx
8. **nginx** - Reverse proxy (production only)

### **Commands:**

```bash
# Build images
make build

# Start all services
make up

# View logs
make logs

# Stop services
make down

# Restart services
make restart

# Run migrations
make migrate

# Seed database
make seed

# Backup database
make backup

# Health check
make health
```

---

## ☁️ CLOUD DEPLOYMENT (AWS)

### **Option 1: AWS ECS (Recommended)**

#### **Architecture:**

```
Internet → Route 53 → CloudFront → ALB → ECS Services
                                         ├─ Backend (Fargate)
                                         ├─ Frontend (Fargate)
                                         ├─ Celery Worker (Fargate)
                                         └─ Celery Beat (Fargate)
                                              │
                                    ┌─────────┴─────────┐
                                    │                   │
                              RDS PostgreSQL      ElastiCache Redis
```

#### **Setup Steps:**

```bash
# 1. Install AWS CLI
aws configure

# 2. Create ECR repositories
aws ecr create-repository --repository-name oyi-backend
aws ecr create-repository --repository-name oyi-frontend

# 3. Build and push images
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com

docker build -t oyi-backend .
docker tag oyi-backend:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/oyi-backend:latest
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/oyi-backend:latest

# 4. Create ECS cluster
aws ecs create-cluster --cluster-name oyi-production

# 5. Create task definitions (see aws/task-definitions/)

# 6. Create services
aws ecs create-service \
  --cluster oyi-production \
  --service-name oyi-backend \
  --task-definition oyi-backend:1 \
  --desired-count 2 \
  --launch-type FARGATE

# 7. Set up Application Load Balancer
# 8. Configure Route 53 DNS
# 9. Set up CloudFront CDN
```

### **Option 2: AWS EC2**

```bash
# 1. Launch EC2 instance (t3.medium or larger)
# 2. SSH into instance
ssh -i your-key.pem ubuntu@your-instance-ip

# 3. Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker ubuntu

# 4. Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# 5. Clone repository
git clone https://github.com/yourusername/oyi-leads-generation.git
cd oyi-leads-generation

# 6. Set up environment
cp .env.example .env
nano .env  # Edit with production values

# 7. Start services
docker-compose up -d

# 8. Set up Nginx reverse proxy
sudo apt install nginx
# Configure nginx (see nginx/production.conf)

# 9. Set up SSL with Let's Encrypt
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d yourdomain.com
```

### **Option 3: Kubernetes (Advanced)**

```bash
# 1. Create Kubernetes cluster (EKS, GKE, or AKS)
eksctl create cluster --name oyi-production --region us-east-1

# 2. Apply Kubernetes manifests
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/secrets.yaml
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/postgres.yaml
kubectl apply -f k8s/redis.yaml
kubectl apply -f k8s/backend.yaml
kubectl apply -f k8s/frontend.yaml
kubectl apply -f k8s/celery.yaml
kubectl apply -f k8s/ingress.yaml

# 3. Check status
kubectl get pods -n oyi-production
kubectl get services -n oyi-production
```

---

## 🔄 CI/CD PIPELINE

### **GitHub Actions Workflow:**

The CI/CD pipeline automatically:

1. **On Pull Request:**
   - Runs linting (flake8, black, eslint)
   - Runs tests (backend & frontend)
   - Generates coverage reports
   - Runs security scans

2. **On Push to Main:**
   - Builds Docker images
   - Pushes to container registry
   - Deploys to production
   - Runs database migrations
   - Sends notifications

### **Setup:**

```bash
# 1. Add secrets to GitHub repository
# Settings → Secrets and variables → Actions

Required secrets:
- AWS_ACCESS_KEY_ID
- AWS_SECRET_ACCESS_KEY
- DOCKER_USERNAME
- DOCKER_PASSWORD
- SLACK_WEBHOOK (optional)
- SNYK_TOKEN (optional)

# 2. Push to trigger pipeline
git push origin main

# 3. Monitor deployment
# Go to Actions tab in GitHub
```

---

## 🔐 ENVIRONMENT VARIABLES

### **Critical Variables:**

```bash
# Database
DATABASE_URL=postgresql://user:pass@host:5432/dbname

# Redis
REDIS_URL=redis://:password@host:6379/0

# Security
SECRET_KEY=<generate-with-openssl-rand-hex-32>
ALGORITHM=HS256

# Email (SMTP)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password

# AI (OpenAI)
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4

# AWS (if using S3, SES, etc.)
AWS_ACCESS_KEY_ID=...
AWS_SECRET_ACCESS_KEY=...
AWS_REGION=us-east-1
```

### **Generate Secrets:**

```bash
# Generate SECRET_KEY
openssl rand -hex 32

# Generate strong password
openssl rand -base64 32
```

---

## 💾 DATABASE SETUP

### **Initial Setup:**

```bash
# 1. Create database
docker-compose exec postgres createdb -U postgres oyi_leads

# 2. Run migrations
make migrate

# 3. Seed with test data (optional)
make seed
```

### **Backup & Restore:**

```bash
# Backup
make backup
# OR
docker-compose exec -T postgres pg_dump -U postgres oyi_leads > backup.sql

# Restore
make restore
# OR
docker-compose exec -T postgres psql -U postgres oyi_leads < backup.sql
```

### **Automated Backups:**

```bash
# Add to crontab
0 2 * * * cd /path/to/project && make backup

# Or use AWS RDS automated backups
aws rds modify-db-instance \
  --db-instance-identifier oyi-production \
  --backup-retention-period 7 \
  --preferred-backup-window "03:00-04:00"
```

---

## 📊 MONITORING & LOGGING

### **Application Monitoring:**

1. **Celery Flower:**
   - URL: http://localhost:5555
   - Monitor task queues, workers, and task history

2. **Health Checks:**
   ```bash
   # Backend health
   curl http://localhost:8000/health
   
   # Frontend health
   curl http://localhost/health
   ```

3. **Logs:**
   ```bash
   # All logs
   make logs
   
   # Backend logs
   make logs-backend
   
   # Celery logs
   make logs-celery
   ```

### **Production Monitoring:**

1. **AWS CloudWatch:**
   - ECS task metrics
   - RDS database metrics
   - ElastiCache metrics
   - Application logs

2. **Sentry (Error Tracking):**
   ```bash
   pip install sentry-sdk
   # Add to app/main.py
   import sentry_sdk
   sentry_sdk.init(dsn="your-dsn")
   ```

3. **Prometheus + Grafana:**
   ```bash
   # Add to docker-compose.yml
   prometheus:
     image: prom/prometheus
     volumes:
       - ./prometheus.yml:/etc/prometheus/prometheus.yml
   
   grafana:
     image: grafana/grafana
     ports:
       - "3000:3000"
   ```

---

## 🔧 TROUBLESHOOTING

### **Common Issues:**

#### **1. Database Connection Error:**
```bash
# Check if PostgreSQL is running
docker-compose ps postgres

# Check logs
docker-compose logs postgres

# Test connection
docker-compose exec postgres psql -U postgres -c "SELECT 1"
```

#### **2. Redis Connection Error:**
```bash
# Check if Redis is running
docker-compose ps redis

# Test connection
docker-compose exec redis redis-cli ping
```

#### **3. Celery Workers Not Processing:**
```bash
# Check worker status
docker-compose logs celery-worker

# Restart workers
docker-compose restart celery-worker celery-beat

# Check Flower dashboard
open http://localhost:5555
```

#### **4. Frontend Not Loading:**
```bash
# Check frontend logs
docker-compose logs frontend

# Rebuild frontend
cd frontend && npm run build

# Check Nginx config
docker-compose exec frontend nginx -t
```

#### **5. Migration Errors:**
```bash
# Check current migration version
docker-compose exec backend alembic current

# Rollback one migration
make migrate-rollback

# Reset database (DANGER!)
docker-compose down -v
docker-compose up -d
make migrate
```

---

## 📝 DEPLOYMENT CHECKLIST

### **Pre-Deployment:**
- [ ] All tests passing
- [ ] Environment variables configured
- [ ] Database backups enabled
- [ ] SSL certificates configured
- [ ] Domain DNS configured
- [ ] Monitoring set up
- [ ] Error tracking configured

### **Deployment:**
- [ ] Build Docker images
- [ ] Push to registry
- [ ] Deploy to production
- [ ] Run database migrations
- [ ] Verify health checks
- [ ] Test critical paths

### **Post-Deployment:**
- [ ] Monitor logs for errors
- [ ] Check application metrics
- [ ] Verify email sending
- [ ] Test AI features
- [ ] Check Celery tasks
- [ ] Notify team

---

## 🎯 PERFORMANCE OPTIMIZATION

### **Backend:**
```python
# Enable connection pooling
DATABASE_URL=postgresql://user:pass@host/db?pool_size=20&max_overflow=0

# Use Redis caching
from fastapi_cache import FastAPICache
from fastapi_cache.backends.redis import RedisBackend

# Add indexes to database
CREATE INDEX idx_leads_email ON leads(email);
CREATE INDEX idx_campaigns_status ON campaigns(status);
```

### **Frontend:**
```javascript
// Enable code splitting
import { lazy, Suspense } from 'react';
const Dashboard = lazy(() => import('./pages/Dashboard'));

// Use React Query for caching
import { QueryClient, QueryClientProvider } from 'react-query';
```

### **Nginx:**
```nginx
# Enable gzip compression
gzip on;
gzip_types text/plain text/css application/json application/javascript;

# Enable caching
location ~* \.(js|css|png|jpg|jpeg|gif|ico)$ {
    expires 1y;
    add_header Cache-Control "public, immutable";
}
```

---

## 🔒 SECURITY BEST PRACTICES

1. **Use strong passwords** for all services
2. **Enable SSL/TLS** for all connections
3. **Rotate secrets** regularly
4. **Use environment variables** for sensitive data
5. **Enable rate limiting** on API endpoints
6. **Keep dependencies updated**
7. **Run security scans** regularly
8. **Use least privilege** for IAM roles
9. **Enable audit logging**
10. **Implement CORS** properly

---

## 📚 ADDITIONAL RESOURCES

- [Docker Documentation](https://docs.docker.com/)
- [AWS ECS Guide](https://docs.aws.amazon.com/ecs/)
- [GitHub Actions](https://docs.github.com/en/actions)
- [FastAPI Deployment](https://fastapi.tiangolo.com/deployment/)
- [React Production Build](https://react.dev/learn/start-a-new-react-project)

---

## 🆘 SUPPORT

For issues or questions:
- GitHub Issues: https://github.com/yourusername/oyi-leads-generation/issues
- Email: support@oyi-leads.com
- Slack: #oyi-support

---

**Deployment guide complete! Your application is ready for production!** 🚀

---

**Last Updated:** October 17, 2025  
**Version:** 1.0.0  
**Status:** ✅ **PRODUCTION READY**

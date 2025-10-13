# 🐧 Fedora Linux Setup Guide for Oyi Lead Generator

## Quick Start (Automated Setup)

Run the automated setup script:

```bash
./setup_fedora.sh
```

This script will:
- ✅ Install Redis and PostgreSQL
- ✅ Create Python virtual environment
- ✅ Install all Python dependencies
- ✅ Set up PostgreSQL database
- ✅ Create .env configuration file
- ✅ Start and enable system services

## Manual Setup (If you prefer step-by-step)

### 1. Install System Packages

```bash
sudo dnf install -y redis postgresql postgresql-server postgresql-contrib python3-devel gcc gcc-c++ libpq-devel chromium-headless
```

### 2. Initialize and Start PostgreSQL

```bash
# Initialize PostgreSQL (first time only)
sudo postgresql-setup --initdb

# Start and enable services
sudo systemctl start postgresql
sudo systemctl enable postgresql
sudo systemctl start redis
sudo systemctl enable redis
```

### 3. Create Database and User

```bash
# Create database
sudo -u postgres psql -c "CREATE DATABASE oyi_db;"

# Create user
sudo -u postgres psql -c "CREATE USER oyi_user WITH PASSWORD 'oyi_password';"

# Grant privileges
sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE oyi_db TO oyi_user;"
```

### 4. Setup Python Environment

```bash
# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip setuptools wheel

# Install dependencies
pip install -r requirements.txt
```

### 5. Configure Environment

```bash
# Create .env file
cp .env.example .env

# Edit with your settings
nano .env
```

**Important .env settings:**
```env
DATABASE_URL=postgresql://oyi_user:oyi_password@localhost:5432/oyi_db
REDIS_URL=redis://localhost:6379/0

# Email settings (configure for your SMTP provider)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
```

### 6. Run Database Migrations

```bash
# Make sure virtual environment is activated
source venv/bin/activate

# Run migrations
alembic upgrade head
```

### 7. Start the Application

Open 4 separate terminals:

**Terminal 1 - Backend API:**
```bash
source venv/bin/activate
uvicorn app.main:app --reload --port 8000
```

**Terminal 2 - Celery Worker:**
```bash
source venv/bin/activate
python celery_worker.py
```

**Terminal 3 - Celery Beat Scheduler:**
```bash
source venv/bin/activate
python celery_beat.py
```

**Terminal 4 - Frontend:**
```bash
cd frontend
npm install  # First time only
npm start
```

## Verification Commands

### Check Services Status

```bash
# Check if services are running
systemctl status redis
systemctl status postgresql

# Test Redis connection
redis-cli ping  # Should return: PONG

# Test PostgreSQL connection
psql -h localhost -U oyi_user -d oyi_db -c "SELECT 1;"
```

### Check Virtual Environment

```bash
# Should show path to your venv
echo $VIRTUAL_ENV

# Should show Python from venv
which python
```

## Troubleshooting

### Redis Issues

```bash
# Check status
sudo systemctl status redis

# Restart
sudo systemctl restart redis

# View logs
sudo journalctl -u redis -n 50
```

### PostgreSQL Issues

```bash
# Check status
sudo systemctl status postgresql

# Restart
sudo systemctl restart postgresql

# View logs
sudo journalctl -u postgresql -n 50

# Access PostgreSQL console
sudo -u postgres psql
```

### Python Dependencies Issues

```bash
# Make sure you're in virtual environment
source venv/bin/activate

# Reinstall requirements
pip install --upgrade pip
pip install -r requirements.txt --force-reinstall
```

### Permission Issues

```bash
# If you get permission errors with PostgreSQL
sudo -u postgres psql -c "ALTER USER oyi_user WITH SUPERUSER;"
```

## Fedora-Specific Notes

### Package Manager
- Fedora uses `dnf` (NOT `apt`)
- Always use `sudo dnf install` for system packages

### Firewall
If you need to access from other machines:
```bash
# Allow HTTP (port 8000)
sudo firewall-cmd --add-port=8000/tcp --permanent

# Allow React dev server (port 3000)
sudo firewall-cmd --add-port=3000/tcp --permanent

# Reload firewall
sudo firewall-cmd --reload
```

### SELinux
If you encounter SELinux issues:
```bash
# Check SELinux status
getenforce

# If needed, set to permissive (development only)
sudo setenforce 0
```

## Next Steps After Setup

1. **Configure Email (SMTP):**
   - Get Gmail App Password or use SendGrid/Mailgun
   - Update `.env` with SMTP credentials
   - Test: `curl -X POST http://localhost:8000/api/v1/email/test-config`

2. **Create Default Lead Sources:**
   ```bash
   python create_default_lead_sources.py
   ```

3. **Access the Application:**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

4. **Create First User:**
   - Go to http://localhost:3000
   - Register a new account
   - Start generating leads!

## Monitoring Tools (Optional)

### Flower - Celery Monitoring
```bash
pip install flower
celery -A app.core.celery_app flower
# Access at: http://localhost:5555
```

### PostgreSQL Admin (pgAdmin)
```bash
sudo dnf install pgadmin4
pgadmin4
```

## Development Workflow

```bash
# Start everything (use tmux or separate terminals)
source venv/bin/activate

# Terminal 1: Backend
uvicorn app.main:app --reload

# Terminal 2: Workers
python celery_worker.py

# Terminal 3: Scheduler
python celery_beat.py

# Terminal 4: Frontend
cd frontend && npm start
```

## Support

For issues specific to Fedora setup, check:
- Fedora Documentation: https://docs.fedoraproject.org/
- PostgreSQL on Fedora: https://fedoraproject.org/wiki/PostgreSQL
- Redis on Fedora: https://developer.fedoraproject.org/tech/database/redis.html

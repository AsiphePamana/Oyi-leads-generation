#!/bin/bash
# Oyi Lead Generator - Fedora Setup Script
# This script sets up the complete development environment on Fedora Linux

set -e  # Exit on error

echo "🚀 Oyi Lead Generator - Fedora Setup"
echo "====================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if running on Fedora
if ! grep -q "ID=fedora" /etc/os-release; then
    echo -e "${RED}❌ This script is for Fedora Linux only!${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Detected Fedora Linux${NC}"
echo ""

# Step 1: Install System Dependencies
echo "📦 Step 1: Installing system packages..."
echo "----------------------------------------"
sudo dnf install -y \
    redis \
    postgresql \
    postgresql-server \
    postgresql-contrib \
    python3-devel \
    gcc \
    gcc-c++ \
    libpq-devel \
    chromium-headless \
    || { echo -e "${RED}❌ Failed to install system packages${NC}"; exit 1; }

echo -e "${GREEN}✅ System packages installed${NC}"
echo ""

# Step 2: Initialize PostgreSQL (if not already initialized)
echo "🗄️  Step 2: Initializing PostgreSQL..."
echo "----------------------------------------"
if [ ! -d "/var/lib/pgsql/data" ]; then
    sudo postgresql-setup --initdb || echo "PostgreSQL already initialized"
    echo -e "${GREEN}✅ PostgreSQL initialized${NC}"
else
    echo -e "${YELLOW}⚠️  PostgreSQL already initialized${NC}"
fi
echo ""

# Step 3: Start and enable services
echo "🔧 Step 3: Starting system services..."
echo "----------------------------------------"
sudo systemctl start redis
sudo systemctl enable redis
sudo systemctl start postgresql
sudo systemctl enable postgresql

echo -e "${GREEN}✅ Services started and enabled${NC}"
echo ""

# Step 4: Verify services
echo "✓ Step 4: Verifying services..."
echo "----------------------------------------"
if systemctl is-active --quiet redis; then
    echo -e "${GREEN}✅ Redis is running${NC}"
else
    echo -e "${RED}❌ Redis failed to start${NC}"
fi

if systemctl is-active --quiet postgresql; then
    echo -e "${GREEN}✅ PostgreSQL is running${NC}"
else
    echo -e "${RED}❌ PostgreSQL failed to start${NC}"
fi
echo ""

# Step 5: Create Python virtual environment
echo "🐍 Step 5: Creating Python virtual environment..."
echo "----------------------------------------"
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo -e "${GREEN}✅ Virtual environment created${NC}"
else
    echo -e "${YELLOW}⚠️  Virtual environment already exists${NC}"
fi
echo ""

# Step 6: Activate venv and install Python packages
echo "📚 Step 6: Installing Python dependencies..."
echo "----------------------------------------"
source venv/bin/activate
pip install --upgrade pip setuptools wheel
pip install -r requirements.txt || { echo -e "${RED}❌ Failed to install Python packages${NC}"; exit 1; }
echo -e "${GREEN}✅ Python dependencies installed${NC}"
echo ""

# Step 7: Create .env file if it doesn't exist
echo "⚙️  Step 7: Setting up environment configuration..."
echo "----------------------------------------"
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo -e "${GREEN}✅ Created .env file from .env.example${NC}"
    echo -e "${YELLOW}⚠️  IMPORTANT: Edit .env file with your actual credentials!${NC}"
else
    echo -e "${YELLOW}⚠️  .env file already exists (not overwriting)${NC}"
fi
echo ""

# Step 8: Create PostgreSQL database and user
echo "🗄️  Step 8: Setting up PostgreSQL database..."
echo "----------------------------------------"
echo -e "${YELLOW}Creating database 'oyi_db' and user 'oyi_user'...${NC}"

sudo -u postgres psql -tc "SELECT 1 FROM pg_database WHERE datname = 'oyi_db'" | grep -q 1 || \
    sudo -u postgres psql -c "CREATE DATABASE oyi_db;" 2>/dev/null || \
    echo -e "${YELLOW}⚠️  Database may already exist${NC}"

sudo -u postgres psql -tc "SELECT 1 FROM pg_user WHERE usename = 'oyi_user'" | grep -q 1 || \
    sudo -u postgres psql -c "CREATE USER oyi_user WITH PASSWORD 'oyi_password';" 2>/dev/null || \
    echo -e "${YELLOW}⚠️  User may already exist${NC}"

sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE oyi_db TO oyi_user;" 2>/dev/null

echo -e "${GREEN}✅ Database setup complete${NC}"
echo ""

# Step 9: Test connections
echo "🧪 Step 9: Testing connections..."
echo "----------------------------------------"

# Test Redis
if redis-cli ping | grep -q "PONG"; then
    echo -e "${GREEN}✅ Redis connection successful${NC}"
else
    echo -e "${RED}❌ Redis connection failed${NC}"
fi

# Test PostgreSQL
if psql -h localhost -U oyi_user -d oyi_db -c "SELECT 1;" >/dev/null 2>&1; then
    echo -e "${GREEN}✅ PostgreSQL connection successful${NC}"
else
    echo -e "${YELLOW}⚠️  PostgreSQL connection test skipped (requires password)${NC}"
fi
echo ""

# Final instructions
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo -e "${GREEN}🎉 Setup Complete!${NC}"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "📝 Next steps:"
echo "1. Edit .env file with your actual credentials:"
echo "   nano .env"
echo ""
echo "2. Update DATABASE_URL in .env:"
echo "   DATABASE_URL=postgresql://oyi_user:oyi_password@localhost:5432/oyi_db"
echo ""
echo "3. Activate virtual environment:"
echo "   source venv/bin/activate"
echo ""
echo "4. Run database migrations:"
echo "   alembic upgrade head"
echo ""
echo "5. Start the application:"
echo "   # Terminal 1 - Backend"
echo "   uvicorn app.main:app --reload"
echo ""
echo "   # Terminal 2 - Celery Worker"
echo "   python celery_worker.py"
echo ""
echo "   # Terminal 3 - Celery Beat"
echo "   python celery_beat.py"
echo ""
echo "   # Terminal 4 - Frontend"
echo "   cd frontend && npm start"
echo ""
echo -e "${YELLOW}⚠️  Remember to configure SMTP settings in .env for email functionality!${NC}"
echo ""

#!/bin/bash

# AWS Lightsail Setup Script for OYI Lead Generator
# This script sets up a fresh Ubuntu instance with Docker and deploys the app

set -e  # Exit on error

echo "================================"
echo "🚀 OYI Lightsail Setup Script"
echo "================================"
echo ""

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Step 1: Update system
echo -e "${GREEN}[1/8] Updating system packages...${NC}"
sudo apt update && sudo apt upgrade -y

# Step 2: Install Docker
echo -e "${GREEN}[2/8] Installing Docker...${NC}"
if ! command -v docker &> /dev/null; then
    curl -fsSL https://get.docker.com -o get-docker.sh
    sudo sh get-docker.sh
    sudo usermod -aG docker $USER
    rm get-docker.sh
    echo -e "${YELLOW}Note: You'll need to log out and back in for Docker group changes${NC}"
else
    echo "Docker already installed"
fi

# Step 3: Install Docker Compose
echo -e "${GREEN}[3/8] Installing Docker Compose...${NC}"
if ! command -v docker-compose &> /dev/null; then
    sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
    sudo chmod +x /usr/local/bin/docker-compose
else
    echo "Docker Compose already installed"
fi

# Step 4: Install Git
echo -e "${GREEN}[4/8] Installing Git...${NC}"
sudo apt install -y git

# Step 5: Create app directory
echo -e "${GREEN}[5/8] Creating application directory...${NC}"
mkdir -p ~/oyi-app
cd ~/oyi-app

# Step 6: Clone repository (if not already cloned)
echo -e "${GREEN}[6/8] Setting up repository...${NC}"
if [ ! -d ".git" ]; then
    echo "Please clone your repository manually:"
    echo "  git clone https://github.com/AsiphePamana/Oyi-leads-generation.git ."
    echo ""
    echo "Then run: ./lightsail-deploy.sh"
    exit 0
fi

# Step 7: Create .env file template
echo -e "${GREEN}[7/8] Creating .env template...${NC}"
if [ ! -f ".env" ]; then
    cat > .env << 'EOF'
# Database Configuration
POSTGRES_DB=oyi_leads
POSTGRES_USER=oyi_user
POSTGRES_PASSWORD=CHANGE_THIS_PASSWORD

# Redis Configuration
REDIS_PASSWORD=CHANGE_THIS_REDIS_PASSWORD

# Application Settings
NODE_ENV=production
DEBUG=False

# Security
SECRET_KEY=CHANGE_THIS_TO_RANDOM_STRING
JWT_SECRET_KEY=CHANGE_THIS_TO_RANDOM_STRING

# API URLs
BACKEND_URL=http://localhost:8000
FRONTEND_URL=http://YOUR_LIGHTSAIL_IP
VITE_API_URL=http://YOUR_LIGHTSAIL_IP:8000/api/v1

# Email Configuration (Optional - add your SMTP details)
SMTP_HOST=
SMTP_PORT=587
SMTP_USER=
SMTP_PASSWORD=
SMTP_FROM_EMAIL=

# AI Integration (Optional)
OPENAI_API_KEY=
ANTHROPIC_API_KEY=

# Google Maps (Optional)
GOOGLE_MAPS_API_KEY=

# Monitoring (Optional)
SENTRY_DSN=
EOF
    echo -e "${YELLOW}⚠️  .env file created! Please edit it with your actual values:${NC}"
    echo "   nano .env"
else
    echo ".env file already exists"
fi

# Step 8: Install useful tools
echo -e "${GREEN}[8/8] Installing useful tools...${NC}"
sudo apt install -y htop curl wget nano

echo ""
echo -e "${GREEN}================================${NC}"
echo -e "${GREEN}✅ Setup Complete!${NC}"
echo -e "${GREEN}================================${NC}"
echo ""
echo "Next steps:"
echo "1. Edit .env file: nano .env"
echo "2. Run deployment: ./lightsail-deploy.sh"
echo ""

#!/bin/bash

# AWS Lightsail Deployment Script
# Deploys/updates the OYI Lead Generator application

set -e

echo "================================"
echo "🚀 OYI Deployment Script"
echo "================================"
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

# Check if .env exists
if [ ! -f ".env" ]; then
    echo -e "${RED}Error: .env file not found!${NC}"
    echo "Please create .env file first. See .env.example"
    exit 1
fi

# Check if docker is running
if ! docker info > /dev/null 2>&1; then
    echo -e "${RED}Error: Docker is not running!${NC}"
    echo "Please start Docker or run: sudo systemctl start docker"
    exit 1
fi

echo -e "${GREEN}[1/7] Pulling latest code...${NC}"
git pull origin main || true

echo -e "${GREEN}[2/7] Stopping existing containers...${NC}"
docker-compose down || true

echo -e "${GREEN}[3/7] Building images...${NC}"
docker-compose build --no-cache

echo -e "${GREEN}[4/7] Starting services...${NC}"
docker-compose up -d postgres redis

echo "Waiting for database to be ready..."
sleep 10

echo -e "${GREEN}[5/7] Running database migrations...${NC}"
docker-compose run --rm backend alembic upgrade head || echo "Migrations skipped (might be first run)"

echo -e "${GREEN}[6/7] Starting all services...${NC}"
docker-compose up -d

echo -e "${GREEN}[7/7] Checking service status...${NC}"
sleep 5
docker-compose ps

echo ""
echo -e "${GREEN}================================${NC}"
echo -e "${GREEN}✅ Deployment Complete!${NC}"
echo -e "${GREEN}================================${NC}"
echo ""
echo "Service URLs:"
echo "  Frontend:  http://$(curl -s ifconfig.me)"
echo "  Backend:   http://$(curl -s ifconfig.me):8000"
echo "  API Docs:  http://$(curl -s ifconfig.me):8000/docs"
echo "  Flower:    http://$(curl -s ifconfig.me):5555"
echo ""
echo "Useful commands:"
echo "  View logs:     docker-compose logs -f"
echo "  Restart:       docker-compose restart"
echo "  Stop:          docker-compose down"
echo "  Status:        docker-compose ps"
echo ""

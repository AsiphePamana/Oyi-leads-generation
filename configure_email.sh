#!/bin/bash
# Email Configuration Helper Script
# This script helps configure SMTP settings for the Oyi Lead Generator

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color
BOLD='\033[1m'

echo -e "${BOLD}${BLUE}╔════════════════════════════════════════════════════════════╗${NC}"
echo -e "${BOLD}${BLUE}║     Email Configuration Helper - Oyi Lead Generator       ║${NC}"
echo -e "${BOLD}${BLUE}╚════════════════════════════════════════════════════════════╝${NC}\n"

# Check if .env exists
if [ ! -f .env ]; then
    echo -e "${YELLOW}⚠️  .env file not found. Creating from .env.example...${NC}"
    if [ -f .env.example ]; then
        cp .env.example .env
        echo -e "${GREEN}✓ Created .env file${NC}\n"
    else
        echo -e "${RED}✗ .env.example not found. Please create .env manually.${NC}"
        exit 1
    fi
fi

echo -e "${BOLD}Choose your email provider:${NC}"
echo "1) Gmail (recommended for testing)"
echo "2) SendGrid (recommended for production)"
echo "3) Mailgun"
echo "4) Custom SMTP"
echo "5) Skip configuration"
echo ""
read -p "Enter choice [1-5]: " choice

case $choice in
    1)
        echo -e "\n${BOLD}${BLUE}Gmail Configuration${NC}"
        echo -e "${YELLOW}Note: You need to enable 2FA and generate an App Password${NC}"
        echo -e "Visit: https://myaccount.google.com/apppasswords\n"
        
        read -p "Enter your Gmail address: " gmail_address
        read -sp "Enter your Gmail App Password: " gmail_password
        echo ""
        
        # Update .env file
        sed -i "s|SMTP_HOST=.*|SMTP_HOST=smtp.gmail.com|g" .env
        sed -i "s|SMTP_PORT=.*|SMTP_PORT=587|g" .env
        sed -i "s|SMTP_USERNAME=.*|SMTP_USERNAME=$gmail_address|g" .env
        sed -i "s|SMTP_PASSWORD=.*|SMTP_PASSWORD=$gmail_password|g" .env
        sed -i "s|SMTP_USE_TLS=.*|SMTP_USE_TLS=true|g" .env
        sed -i "s|SMTP_USE_SSL=.*|SMTP_USE_SSL=false|g" .env
        sed -i "s|EMAIL_FROM_ADDRESS=.*|EMAIL_FROM_ADDRESS=$gmail_address|g" .env
        sed -i "s|EMAIL_REPLY_TO=.*|EMAIL_REPLY_TO=$gmail_address|g" .env
        sed -i "s|EMAIL_RATE_LIMIT_PER_MINUTE=.*|EMAIL_RATE_LIMIT_PER_MINUTE=10|g" .env
        sed -i "s|EMAIL_RATE_LIMIT_PER_HOUR=.*|EMAIL_RATE_LIMIT_PER_HOUR=100|g" .env
        sed -i "s|EMAIL_RATE_LIMIT_PER_DAY=.*|EMAIL_RATE_LIMIT_PER_DAY=500|g" .env
        
        echo -e "${GREEN}✓ Gmail configuration saved${NC}"
        ;;
        
    2)
        echo -e "\n${BOLD}${BLUE}SendGrid Configuration${NC}"
        read -p "Enter your SendGrid API Key: " sendgrid_key
        read -p "Enter your From Email Address: " from_email
        
        sed -i "s|SMTP_HOST=.*|SMTP_HOST=smtp.sendgrid.net|g" .env
        sed -i "s|SMTP_PORT=.*|SMTP_PORT=587|g" .env
        sed -i "s|SMTP_USERNAME=.*|SMTP_USERNAME=apikey|g" .env
        sed -i "s|SMTP_PASSWORD=.*|SMTP_PASSWORD=$sendgrid_key|g" .env
        sed -i "s|SMTP_USE_TLS=.*|SMTP_USE_TLS=true|g" .env
        sed -i "s|SMTP_USE_SSL=.*|SMTP_USE_SSL=false|g" .env
        sed -i "s|EMAIL_FROM_ADDRESS=.*|EMAIL_FROM_ADDRESS=$from_email|g" .env
        sed -i "s|EMAIL_REPLY_TO=.*|EMAIL_REPLY_TO=$from_email|g" .env
        sed -i "s|EMAIL_RATE_LIMIT_PER_MINUTE=.*|EMAIL_RATE_LIMIT_PER_MINUTE=50|g" .env
        sed -i "s|EMAIL_RATE_LIMIT_PER_HOUR=.*|EMAIL_RATE_LIMIT_PER_HOUR=1000|g" .env
        sed -i "s|EMAIL_RATE_LIMIT_PER_DAY=.*|EMAIL_RATE_LIMIT_PER_DAY=5000|g" .env
        
        echo -e "${GREEN}✓ SendGrid configuration saved${NC}"
        ;;
        
    3)
        echo -e "\n${BOLD}${BLUE}Mailgun Configuration${NC}"
        read -p "Enter your Mailgun SMTP username: " mailgun_user
        read -sp "Enter your Mailgun SMTP password: " mailgun_pass
        echo ""
        read -p "Enter your From Email Address: " from_email
        
        sed -i "s|SMTP_HOST=.*|SMTP_HOST=smtp.mailgun.org|g" .env
        sed -i "s|SMTP_PORT=.*|SMTP_PORT=587|g" .env
        sed -i "s|SMTP_USERNAME=.*|SMTP_USERNAME=$mailgun_user|g" .env
        sed -i "s|SMTP_PASSWORD=.*|SMTP_PASSWORD=$mailgun_pass|g" .env
        sed -i "s|SMTP_USE_TLS=.*|SMTP_USE_TLS=true|g" .env
        sed -i "s|SMTP_USE_SSL=.*|SMTP_USE_SSL=false|g" .env
        sed -i "s|EMAIL_FROM_ADDRESS=.*|EMAIL_FROM_ADDRESS=$from_email|g" .env
        sed -i "s|EMAIL_REPLY_TO=.*|EMAIL_REPLY_TO=$from_email|g" .env
        sed -i "s|EMAIL_RATE_LIMIT_PER_MINUTE=.*|EMAIL_RATE_LIMIT_PER_MINUTE=50|g" .env
        sed -i "s|EMAIL_RATE_LIMIT_PER_HOUR=.*|EMAIL_RATE_LIMIT_PER_HOUR=1000|g" .env
        sed -i "s|EMAIL_RATE_LIMIT_PER_DAY=.*|EMAIL_RATE_LIMIT_PER_DAY=5000|g" .env
        
        echo -e "${GREEN}✓ Mailgun configuration saved${NC}"
        ;;
        
    4)
        echo -e "\n${BOLD}${BLUE}Custom SMTP Configuration${NC}"
        read -p "SMTP Host: " smtp_host
        read -p "SMTP Port: " smtp_port
        read -p "SMTP Username: " smtp_user
        read -sp "SMTP Password: " smtp_pass
        echo ""
        read -p "Use TLS? (true/false): " use_tls
        read -p "From Email Address: " from_email
        
        sed -i "s|SMTP_HOST=.*|SMTP_HOST=$smtp_host|g" .env
        sed -i "s|SMTP_PORT=.*|SMTP_PORT=$smtp_port|g" .env
        sed -i "s|SMTP_USERNAME=.*|SMTP_USERNAME=$smtp_user|g" .env
        sed -i "s|SMTP_PASSWORD=.*|SMTP_PASSWORD=$smtp_pass|g" .env
        sed -i "s|SMTP_USE_TLS=.*|SMTP_USE_TLS=$use_tls|g" .env
        sed -i "s|EMAIL_FROM_ADDRESS=.*|EMAIL_FROM_ADDRESS=$from_email|g" .env
        sed -i "s|EMAIL_REPLY_TO=.*|EMAIL_REPLY_TO=$from_email|g" .env
        
        echo -e "${GREEN}✓ Custom SMTP configuration saved${NC}"
        ;;
        
    5)
        echo -e "${YELLOW}⚠️  Skipping configuration${NC}"
        exit 0
        ;;
        
    *)
        echo -e "${RED}✗ Invalid choice${NC}"
        exit 1
        ;;
esac

echo ""
echo -e "${BOLD}${GREEN}Configuration complete!${NC}\n"

# Test the configuration
echo -e "${BOLD}Would you like to test the configuration now?${NC}"
read -p "Test configuration? (y/n): " test_choice

if [ "$test_choice" = "y" ] || [ "$test_choice" = "Y" ]; then
    echo -e "\n${BLUE}Running infrastructure test...${NC}\n"
    source venv/bin/activate
    python test_email_infrastructure.py
fi

echo ""
echo -e "${BOLD}${BLUE}Next Steps:${NC}"
echo -e "1. Start Redis: ${GREEN}redis-server${NC}"
echo -e "2. Start Backend: ${GREEN}uvicorn app.main:app --reload${NC}"
echo -e "3. Start Celery Worker: ${GREEN}python celery_worker.py${NC}"
echo -e "4. Start Celery Beat: ${GREEN}python celery_beat.py${NC}"
echo ""
echo -e "${GREEN}✓ Email infrastructure is ready!${NC}"

#!/bin/bash

# Terminal-based Session Timeout Test Runner
# This script simplifies running the session timeout test

# Colors for terminal output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Print header
echo -e "${BLUE}=================================${NC}"
echo -e "${BLUE}  SESSION TIMEOUT TEST RUNNER${NC}"
echo -e "${BLUE}=================================${NC}"
echo ""

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo -e "${RED}Node.js is not installed. Please install Node.js first.${NC}"
    exit 1
fi

# Check if npm is installed
if ! command -v npm &> /dev/null; then
    echo -e "${RED}npm is not installed. Please install npm first.${NC}"
    exit 1
fi

# Install dependencies if needed
if [ ! -d "node_modules" ]; then
    echo -e "${YELLOW}Installing dependencies...${NC}"
    npm install
fi

# Prompt for credentials if not provided
if [ $# -lt 3 ]; then
    echo -e "${GREEN}Please provide the following information:${NC}"
    read -p "Application URL (e.g., http://localhost:3000): " APP_URL
    read -p "Email: " EMAIL
    read -p "Password: " -s PASSWORD
    echo ""
    read -p "Test duration in minutes [35]: " DURATION
    DURATION=${DURATION:-35}
    read -p "Run in headless mode? (y/n) [y]: " HEADLESS_INPUT
    HEADLESS_INPUT=${HEADLESS_INPUT:-y}
    
    if [[ $HEADLESS_INPUT == "y" ]]; then
        HEADLESS="true"
    else
        HEADLESS="false"
    fi
else
    APP_URL=$1
    EMAIL=$2
    PASSWORD=$3
    DURATION=${4:-35}
    HEADLESS=${5:-true}
fi

echo ""
echo -e "${YELLOW}Running session timeout test with:${NC}"
echo -e "${BLUE}• URL:${NC} $APP_URL"
echo -e "${BLUE}• Email:${NC} $EMAIL"
echo -e "${BLUE}• Duration:${NC} $DURATION minutes"
echo -e "${BLUE}• Headless:${NC} $HEADLESS"
echo ""

# Run the test
echo -e "${GREEN}Starting test...${NC}"
node terminal_session_test.js --url="$APP_URL" --email="$EMAIL" --password="$PASSWORD" --duration="$DURATION" --headless="$HEADLESS"

# Make script executable
chmod +x run_session_test.sh

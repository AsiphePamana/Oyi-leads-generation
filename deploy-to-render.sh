#!/bin/bash
# Quick deployment script for Render
# Run this to prepare your codebase for deployment

echo "🚀 OYI LEAD GENERATOR - RENDER DEPLOYMENT PREPARATION"
echo "===================================================="
echo

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check if git is initialized
if [ ! -d .git ]; then
    echo -e "${YELLOW}⚠️  Git not initialized. Initializing...${NC}"
    git init
    echo -e "${GREEN}✅ Git initialized${NC}"
fi

# Check if requirements.txt exists
if [ ! -f requirements.txt ]; then
    echo -e "${RED}❌ requirements.txt not found!${NC}"
    exit 1
fi

# Check if Dockerfile exists
if [ ! -f Dockerfile ]; then
    echo -e "${RED}❌ Dockerfile not found!${NC}"
    exit 1
fi

# Check if render.yaml exists
if [ ! -f render.yaml ]; then
    echo -e "${RED}❌ render.yaml not found!${NC}"
    exit 1
fi

echo -e "${GREEN}✅ All required files present${NC}"
echo

# Generate SECRET_KEY if needed
echo "🔐 Generating SECRET_KEY..."
SECRET_KEY=$(openssl rand -hex 32)
echo -e "${GREEN}✅ SECRET_KEY generated: ${SECRET_KEY}${NC}"
echo "   Copy this for Render environment variables!"
echo

# Create .gitignore if it doesn't exist
if [ ! -f .gitignore ]; then
    echo "📝 Creating .gitignore..."
    cat > .gitignore << 'EOF'
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
venv/
env/
ENV/
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Environment
.env
.env.local
.env.*.local

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# Logs
*.log
logs/
celery.log

# Database
*.db
*.sqlite
*.sqlite3

# Uploads
uploads/

# OS
.DS_Store
Thumbs.db

# Frontend
frontend/node_modules/
frontend/dist/
frontend/build/
frontend/.env.local

# Testing
.coverage
htmlcov/
.pytest_cache/
.mypy_cache/

# Docker
docker-compose.override.yml
EOF
    echo -e "${GREEN}✅ .gitignore created${NC}"
fi

echo
echo "📋 PRE-DEPLOYMENT CHECKLIST:"
echo "============================"
echo

# Check if user has GitHub repo
read -p "Have you created a GitHub repository? (y/n): " has_repo
if [ "$has_repo" != "y" ]; then
    echo -e "${YELLOW}⚠️  Create a GitHub repository first!${NC}"
    echo "   1. Go to: https://github.com/new"
    echo "   2. Create repository: oyi-lead-generator"
    echo "   3. Don't initialize with README"
    echo
fi

# Check if user has Render account
read -p "Have you created a Render.com account? (y/n): " has_render
if [ "$has_render" != "y" ]; then
    echo -e "${YELLOW}⚠️  Create a Render account first!${NC}"
    echo "   Go to: https://render.com/signup"
    echo
fi

echo
echo "🎯 NEXT STEPS:"
echo "============="
echo
echo "1. Add files to git:"
echo "   git add ."
echo "   git commit -m 'Ready for Render deployment'"
echo
echo "2. Add GitHub remote:"
echo "   git remote add origin https://github.com/YOUR_USERNAME/oyi-lead-generator.git"
echo
echo "3. Push to GitHub:"
echo "   git push -u origin main"
echo
echo "4. Deploy to Render:"
echo "   - Go to: https://render.com/dashboard"
echo "   - Click: New + → Blueprint"
echo "   - Select your repository"
echo "   - Render will detect render.yaml and deploy automatically!"
echo
echo "5. Add environment variables in Render Dashboard:"
echo "   SECRET_KEY=${SECRET_KEY}"
echo "   (Copy the SECRET_KEY above!)"
echo
echo -e "${GREEN}✅ Preparation complete!${NC}"
echo
echo "📖 Read RENDER_DEPLOYMENT_GUIDE.md for detailed instructions"
echo

# Offer to commit and push
read -p "Would you like to commit and prepare for push now? (y/n): " do_commit
if [ "$do_commit" = "y" ]; then
    git add .
    git status
    echo
    read -p "Commit message (or press Enter for default): " commit_msg
    if [ -z "$commit_msg" ]; then
        commit_msg="Ready for Render deployment"
    fi
    git commit -m "$commit_msg"
    echo -e "${GREEN}✅ Files committed!${NC}"
    echo
    echo "Next: Add remote and push:"
    echo "   git remote add origin https://github.com/YOUR_USERNAME/oyi-lead-generator.git"
    echo "   git push -u origin main"
fi

echo
echo "🎉 Ready for deployment!"

# 🚀 Quick Start Guide

## Start Both Servers

### Terminal 1: Backend
```bash
cd ~/Documents/Development/Oyi\ Lead\ Generation/Oyi-backend/Oyi-leads-generation
source venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Terminal 2: Frontend
```bash
cd ~/Documents/Development/Oyi\ Lead\ Generation/Oyi-backend/Oyi-leads-generation/frontend
npm run dev
```

## Access the Application

- **Frontend:** http://localhost:3000
- **Backend API Docs:** http://localhost:8000/docs
- **Backend Health:** http://localhost:8000/health

## Login Credentials

- **Email:** admin@sics.coza
- **Password:** TestPassword123

## Test the Fixed Pages

1. Login to the application
2. Click "Templates" in sidebar → Should load correctly ✅
3. Click "Campaigns" in sidebar → Should load correctly ✅
4. Try creating a template
5. Try creating a campaign

## Stop Servers

- Press `Ctrl+C` in each terminal

## Troubleshooting

### Backend won't start
- Check if PostgreSQL is running: `sudo systemctl status postgresql`
- Check if port 8000 is in use: `lsof -i :8000`
- Check database connection in `.env` file

### Frontend won't start
- Check if port 3000 is in use: `lsof -i :3000`
- Run `npm install` if dependencies are missing
- Check if `frontend/.env` file exists

### Pages show blank
- Hard refresh: `Ctrl+Shift+R`
- Open DevTools (F12) and check Console for errors
- Check Network tab for failed API calls

## Quick Commands

```bash
# Check if servers are running
curl http://localhost:8000/health
curl http://localhost:3000

# Kill processes on ports
kill -9 $(lsof -t -i:8000)  # Kill backend
kill -9 $(lsof -t -i:3000)  # Kill frontend

# View logs
tail -f /tmp/backend.log
tail -f /tmp/frontend.log
```

## What's Working

✅ Authentication & Authorization
✅ Lead Management (Dashboard, Leads page)
✅ Templates Page (Create, Edit, Delete, Duplicate)
✅ Campaigns Page (Create, Send, Pause, Resume, Delete)
✅ Error Handling
✅ Loading States
✅ Backend API Integration

## What's Next

⚠️ SMTP Configuration (for actual email sending)
⚠️ OpenAI Configuration (for AI email generation)
⚠️ Notifications System
⚠️ Admin Dashboards

---

**Happy Testing! 🎉**

# 🚀 API Usage Monitoring - Quick Start Guide

## ✅ **IMPLEMENTATION STATUS: COMPLETE**

Phase 1 API Usage Monitoring is fully implemented and ready to use!

---

## 🎯 **WHAT YOU HAVE:**

### **Monitoring Dashboard:**
- **URL:** http://localhost:3000/super-admin/api-usage
- **Access:** Super Admin only
- **Features:** Real-time monitoring, alerts, usage tracking

### **5 API Services:**
1. ✅ **OpenAI** (AI Email Generation) - 300,000 requests/month
2. ✅ **Apify Google Maps** (Location Scraping) - 60,000 requests/month
3. ✅ **Apify LinkedIn** (Profile Scraping) - 60,000 requests/month
4. ✅ **Apify Facebook** (Social Scraping) - 60,000 requests/month
5. ✅ **Hunter.io** (Email Verification) - 500 requests/month

---

## 🚀 **GET STARTED (3 Steps):**

### **Step 1: Ensure Services are Running**
```bash
# Backend should be running on port 8000
lsof -i:8000

# Frontend should be running on port 3000
lsof -i:3000

# If not running:
bash start-all.sh           # Backend
cd frontend && npm run dev  # Frontend (in another terminal)
```

### **Step 2: Access the Dashboard**
```
1. Open browser: http://localhost:3000
2. Login as Super Admin
3. Navigate to: API Usage (in sidebar)
```

### **Step 3: View Your API Usage**
You should see:
- 5 service cards with usage stats
- Progress bars showing current usage
- Status indicators (Healthy/Warning/Critical)
- Refresh button for manual updates

---

## 📊 **WHAT YOU'LL SEE:**

### **Dashboard Layout:**
```
┌─────────────────────────────────────────────────────┐
│ API Usage Monitoring              [🔄 Refresh]      │
│ Track external API usage and quotas                 │
├─────────────────────────────────────────────────────┤
│                                                      │
│ ┌──────────────────┐  ┌──────────────────┐        │
│ │ OpenAI      ✓    │  │ Google Maps  ✓   │        │
│ │                  │  │                  │        │
│ │ Usage: 0.0%      │  │ Usage: 0.0%      │        │
│ │ [          ] 0%  │  │ [          ] 0%  │        │
│ │                  │  │                  │        │
│ │ 0 / 300,000      │  │ 0 / 60,000       │        │
│ │ Remaining: 300k  │  │ Remaining: 60k   │        │
│ │ Status: NORMAL   │  │ Status: NORMAL   │        │
│ └──────────────────┘  └──────────────────┘        │
│                                                      │
│ [More service cards below...]                       │
└─────────────────────────────────────────────────────┘
```

---

## 🧪 **TEST THE SYSTEM:**

### **Test 1: View Current Stats**
```bash
# Should show all services at 0% usage (fresh start)
✅ 5 services displayed
✅ All showing 0.0% usage
✅ All status: NORMAL
✅ All progress bars empty (green)
```

### **Test 2: Simulate Usage (Optional)**
```bash
# From project root, activate venv
source venv/bin/activate

# Run Python shell
python3 << EOF
from app.core.database import SessionLocal
from app.services.api_usage_service import api_usage_service
from app.models.api_usage import APIProvider

db = SessionLocal()

# Simulate 100 OpenAI requests
api_usage_service.track_usage(
    db=db,
    provider=APIProvider.OPENAI,
    credits_used=100,
    success=True
)

print("✅ Tracked 100 OpenAI requests")
print(f"Current usage: {api_usage_service.get_usage_stats(db)}")

db.close()
EOF
```

### **Test 3: Refresh Dashboard**
```
1. Go to dashboard: http://localhost:3000/super-admin/api-usage
2. Click [Refresh] button
3. Should see updated usage (100 requests for OpenAI)
4. Progress bar should show ~0.03%
```

---

## 🎨 **UNDERSTANDING THE UI:**

### **Progress Bar Colors:**
- **Green (0-69%):** 🟢 Healthy - Normal usage
- **Yellow (70-89%):** 🟡 Warning - Monitor usage
- **Orange (90-94%):** 🟠 Critical - Plan upgrade
- **Red (95-100%):** 🔴 Alert - Immediate action needed

### **Status Badges:**
- **NORMAL:** ✅ Below 70% usage
- **WARNING:** ⚠️ 70-89% usage
- **CRITICAL:** 🚨 90%+ usage
- **EXCEEDED:** ❌ At 100% (service blocked)

### **Alert Notifications:**
When usage reaches thresholds, you'll see:
```
┌────────────────────────────────────────────────┐
│ 🔔 API Usage Alerts (1)                        │
│ ┌────────────────────────────────────────────┐ │
│ │ ⚠️ WARNING: OpenAI API usage at 85.3%     │ │
│ │ openai • Today at 10:15 AM      [Dismiss] │ │
│ └────────────────────────────────────────────┘ │
└────────────────────────────────────────────────┘
```

---

## 💻 **INTEGRATE WITH YOUR CODE:**

### **Example 1: Check Quota Before API Call**
```python
from app.services.api_usage_service import api_usage_service
from app.models.api_usage import APIProvider
from fastapi import HTTPException

async def your_ai_function(db: Session):
    # Check if quota available
    if not api_usage_service.check_quota_available(db, APIProvider.OPENAI):
        raise HTTPException(
            status_code=423,
            detail="OpenAI API quota exceeded. Please upgrade."
        )
    
    # Proceed with API call...
```

### **Example 2: Track Usage After API Call**
```python
# After successful API call
api_usage_service.track_usage(
    db=db,
    provider=APIProvider.OPENAI,
    credits_used=1,
    requests_count=1,
    success=True,
    organization_id=current_org.id,
    user_id=current_user.id
)
```

### **Example 3: Track Failed Calls**
```python
try:
    result = await external_api_call()
    api_usage_service.track_usage(db, APIProvider.OPENAI, success=True)
except Exception as e:
    # Track failure
    api_usage_service.track_usage(
        db=db,
        provider=APIProvider.OPENAI,
        success=False,
        error_message=str(e)
    )
    raise
```

---

## 🔧 **CONFIGURATION:**

### **Update Quota Limits:**

**Option 1: Via Environment Variables**
```bash
# Edit .env file
AI_REQUESTS_PER_DAY=20000  # Increase limit
SCRAPING_REQUESTS_PER_DAY=5000

# Re-run initialization
source venv/bin/activate
python scripts/initialize_api_monitoring.py
```

**Option 2: Via API**
```bash
curl -X PUT http://localhost:8000/api/v1/super-admin/usage/quotas/openai \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "monthly_limit": 500000,
    "notify_at_percentage": 85
  }'
```

### **Adjust Alert Thresholds:**
```python
# Default: 80% (can be changed per service)
{
  "notify_at_percentage": 85  # Alert at 85% instead of 80%
}
```

---

## 🔄 **AUTO-REFRESH:**

The dashboard automatically refreshes every **5 minutes** to show latest data.

**Manual Refresh:**
- Click the **[🔄 Refresh]** button anytime
- Fetches latest stats from backend
- Updates all service cards

**To change refresh interval:**
```typescript
// Edit: frontend/src/components/super-admin/APIUsageDashboard.tsx
// Line 39: change 300000 (5 min) to desired milliseconds
const interval = setInterval(() => {
  fetchUsageStats();
  fetchNotifications();
}, 300000);  // 300000ms = 5 minutes
```

---

## 📅 **MONTHLY RESET:**

### **Automatic Reset (Recommended):**
Set up a cron job to reset monthly:
```bash
# Edit crontab
crontab -e

# Add this line (runs 1st of month at midnight)
0 0 1 * * cd /path/to/project && source venv/bin/activate && python -c "from app.services.api_usage_service import api_usage_service; from app.core.database import SessionLocal; db = SessionLocal(); api_usage_service.reset_monthly_usage(db); db.close()"
```

### **Manual Reset (For Testing):**
```bash
source venv/bin/activate
python -c "from app.services.api_usage_service import api_usage_service; from app.core.database import SessionLocal; db = SessionLocal(); api_usage_service.reset_monthly_usage(db); print('✅ Monthly usage reset'); db.close()"
```

---

## 🐛 **TROUBLESHOOTING:**

### **Issue: Dashboard shows "No data" or loading forever**
**Solution:**
```bash
# 1. Check backend is running
curl http://localhost:8000/health

# 2. Check database tables exist
source venv/bin/activate
python -c "from app.models.api_usage import APIQuota; from app.core.database import SessionLocal; db = SessionLocal(); print(f'Quotas: {db.query(APIQuota).count()}'); db.close()"

# 3. Re-run initialization if needed
python scripts/initialize_api_monitoring.py
```

### **Issue: All services show "Inactive"**
**Solution:**
```bash
# Check .env has valid API keys
grep -E "OPENAI_API_KEY|APIFY_API_KEY|HUNTER_IO_API_KEY" .env

# Ensure keys don't start with "your-" or "sk-your-"
# Re-run initialization after fixing
python scripts/initialize_api_monitoring.py
```

### **Issue: Usage not updating**
**Solution:**
```bash
# 1. Verify tracking is being called in your code
# 2. Check database for logs
source venv/bin/activate
python -c "from app.models.api_usage import APIUsageLog; from app.core.database import SessionLocal; db = SessionLocal(); print(f'Total logs: {db.query(APIUsageLog).count()}'); db.close()"

# 3. Try manual tracking (see Test 2 above)
```

---

## 📱 **MOBILE ACCESS:**

The dashboard is responsive and works on mobile:
- ✅ Cards stack vertically
- ✅ Touch-friendly buttons
- ✅ Readable on small screens
- ✅ Same functionality as desktop

---

## 🎯 **NEXT STEPS:**

### **Recommended Actions:**

1. **✅ Integrate Tracking:** Add `track_usage()` calls to your existing API functions
2. **✅ Test Alerts:** Manually increase usage to 80% to see alert system
3. **✅ Set Up Cron:** Configure monthly reset automation
4. **✅ Monitor Daily:** Check dashboard daily for usage patterns
5. **⏳ Plan Phase 2:** Consider adding usage charts and cost tracking

### **Phase 2 Features (Future):**
- Usage history graphs (30-day trends)
- Cost tracking and budgeting
- Email notifications
- Daily/weekly reports
- Export to CSV
- Per-organization breakdown

---

## ✅ **VERIFICATION CHECKLIST:**

Run through this checklist to ensure everything works:

- [ ] Backend running on port 8000
- [ ] Frontend running on port 3000
- [ ] Can access dashboard at http://localhost:3000/super-admin/api-usage
- [ ] See 5 service cards
- [ ] All services show 0% usage (fresh install)
- [ ] Refresh button works
- [ ] Can login as super admin
- [ ] Dashboard updates on refresh
- [ ] No console errors

---

## 📞 **SUPPORT:**

**Documentation:**
- Full guide: `API_USAGE_MONITORING_PHASE1_COMPLETE.md`
- Quick start: This file
- API reference: `app/api/v1/api_usage.py`

**Key Files:**
- Dashboard: `frontend/src/components/super-admin/APIUsageDashboard.tsx`
- Backend service: `app/services/api_usage_service.py`
- Models: `app/models/api_usage.py`
- Initialization: `scripts/initialize_api_monitoring.py`

---

## 🎉 **YOU'RE READY!**

**Your API Usage Monitoring system is complete and working!**

**Quick access:**
```
🌐 Dashboard: http://localhost:3000/super-admin/api-usage
📊 API Docs: http://localhost:8000/docs
🔧 Initialize: python scripts/initialize_api_monitoring.py
```

**Start monitoring your APIs now!** 🚀

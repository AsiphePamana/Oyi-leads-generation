# 🚀 QUICK START GUIDE - Package Request System

**Last Updated:** October 16, 2025, 8:55 PM

---

## ⚡ **IMMEDIATE DEPLOYMENT STEPS:**

### **Step 1: Run Database Migration**

```bash
# Navigate to project directory
cd "/home/asiphepamana/Documents/Development/Oyi Lead Generation/Oyi-backend/Oyi-leads-generation"

# Run migration
alembic upgrade head

# Verify migration
psql -d your_database -c "SELECT * FROM package_requests LIMIT 1;"
```

**Expected Output:**
```
INFO  [alembic.runtime.migration] Running upgrade fix_invitations_table -> add_package_requests
```

---

### **Step 2: Restart Backend Server**

```bash
# If running with uvicorn
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Or if using docker
docker-compose restart backend
```

---

### **Step 3: Verify API Endpoints**

Open browser and go to:
```
http://localhost:8000/docs
```

Look for these new endpoints:
- ✅ `GET /api/v1/packages`
- ✅ `POST /api/v1/package-requests`
- ✅ `GET /api/v1/package-requests/my-requests`
- ✅ `GET /api/v1/super-admin/package-requests`
- ✅ `POST /api/v1/super-admin/package-requests/{request_id}/approve`
- ✅ `POST /api/v1/super-admin/package-requests/{request_id}/reject`

---

### **Step 4: Test with Frontend**

```bash
# Navigate to frontend directory
cd frontend

# Start frontend (if not running)
npm run dev
```

**Test Flow:**
1. Login as regular user
2. Navigate to `/packages`
3. Click "Request Package"
4. Verify request appears as "Pending"
5. Login as super admin
6. Navigate to `/super-admin/package-requests`
7. Click "Approve" on the request
8. Verify user gets access

---

## 🧪 **TESTING COMMANDS:**

### **Test User Endpoints:**

```bash
# Get auth token first
TOKEN="your_jwt_token_here"

# List packages
curl -X GET "http://localhost:8000/api/v1/packages" \
  -H "Authorization: Bearer $TOKEN"

# Request package
curl -X POST "http://localhost:8000/api/v1/package-requests" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"package_id": 2}'

# Get my requests
curl -X GET "http://localhost:8000/api/v1/package-requests/my-requests" \
  -H "Authorization: Bearer $TOKEN"
```

### **Test Super Admin Endpoints:**

```bash
# Get super admin token
ADMIN_TOKEN="super_admin_jwt_token_here"

# List all requests
curl -X GET "http://localhost:8000/api/v1/super-admin/package-requests" \
  -H "Authorization: Bearer $ADMIN_TOKEN"

# Approve request
curl -X POST "http://localhost:8000/api/v1/super-admin/package-requests/1/approve" \
  -H "Authorization: Bearer $ADMIN_TOKEN"

# Reject request
curl -X POST "http://localhost:8000/api/v1/super-admin/package-requests/2/reject" \
  -H "Authorization: Bearer $ADMIN_TOKEN"
```

---

## 📧 **EMAIL CONFIGURATION:**

### **Required Environment Variables:**

Add to your `.env` file:

```env
# Email Configuration
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
FROM_EMAIL=noreply@oyileadgen.com
FROM_NAME=Oyi Lead Generator

# Frontend URL (for email links)
FRONTEND_URL=http://localhost:3000
```

### **Gmail App Password Setup:**

1. Go to Google Account settings
2. Security → 2-Step Verification
3. App passwords → Generate new
4. Copy password to `SMTP_PASSWORD`

---

## 🐛 **TROUBLESHOOTING:**

### **Migration Fails:**

```bash
# Check current migration version
alembic current

# If stuck, try:
alembic downgrade -1
alembic upgrade head

# Check database connection
psql -d your_database -c "SELECT version();"
```

### **Endpoints Not Showing:**

```bash
# Verify import in api.py
grep "package_requests" app/api/v1/api.py

# Check for syntax errors
python -m py_compile app/api/v1/package_requests.py

# Restart server with verbose logging
uvicorn app.main:app --reload --log-level debug
```

### **Email Not Sending:**

```bash
# Test SMTP connection
python -c "
import smtplib
smtp = smtplib.SMTP('smtp.gmail.com', 587)
smtp.starttls()
smtp.login('your-email@gmail.com', 'your-app-password')
print('SMTP connection successful!')
smtp.quit()
"

# Check email function
# Look for errors in server logs
```

---

## 📊 **VERIFICATION CHECKLIST:**

### **Database:**
- [ ] Migration ran successfully
- [ ] `package_requests` table exists
- [ ] `requeststatus` enum exists
- [ ] Indexes created
- [ ] Foreign keys working

### **API:**
- [ ] All 6 endpoints visible in `/docs`
- [ ] User can list packages
- [ ] User can submit request
- [ ] Admin can see all requests
- [ ] Admin can approve request
- [ ] Admin can reject request

### **Frontend:**
- [ ] `/packages` page loads
- [ ] Package cards display
- [ ] "Request Package" button works
- [ ] Status shows "Pending"
- [ ] Admin page shows requests
- [ ] Approve/Reject buttons work

### **Emails:**
- [ ] Admin receives new request email
- [ ] User receives approval email
- [ ] User receives rejection email
- [ ] Email links work
- [ ] HTML formatting correct

---

## 🎯 **COMMON ISSUES & SOLUTIONS:**

### **Issue: "Table already exists"**
```bash
# Solution: Table was created manually
# Drop it and run migration again
psql -d your_database -c "DROP TABLE IF EXISTS package_requests CASCADE;"
alembic upgrade head
```

### **Issue: "Enum type already exists"**
```bash
# Solution: Drop and recreate
psql -d your_database -c "DROP TYPE IF EXISTS requeststatus CASCADE;"
alembic upgrade head
```

### **Issue: "Module 'package_requests' not found"**
```bash
# Solution: Check file location and import
ls -la app/api/v1/package_requests.py
# Restart Python server to reload modules
```

### **Issue: "User has no organization"**
```bash
# Solution: Create organization for user
# Or assign existing organization
psql -d your_database -c "
UPDATE users 
SET organization_id = 1 
WHERE id = your_user_id;
"
```

---

## 📈 **MONITORING:**

### **Check Request Stats:**

```sql
-- Total requests
SELECT COUNT(*) FROM package_requests;

-- Requests by status
SELECT status, COUNT(*) 
FROM package_requests 
GROUP BY status;

-- Recent requests
SELECT pr.*, u.email, p.display_name
FROM package_requests pr
JOIN users u ON pr.user_id = u.id
JOIN packages p ON pr.package_id = p.id
ORDER BY pr.requested_at DESC
LIMIT 10;
```

### **Check Email Queue:**

```bash
# If using Celery for background tasks
celery -A app.core.celery_app inspect active

# Check email logs
tail -f logs/email.log
```

---

## 🔄 **ROLLBACK (If Needed):**

### **Rollback Migration:**

```bash
# Rollback one version
alembic downgrade -1

# Verify table removed
psql -d your_database -c "\dt package_requests"
# Should return: "Did not find any relation named 'package_requests'"
```

### **Remove API Endpoints:**

```bash
# Comment out in api.py
# api_router.include_router(package_requests.router, tags=["package-requests"])

# Restart server
```

---

## ✅ **SUCCESS INDICATORS:**

You'll know everything is working when:

1. ✅ Migration completes without errors
2. ✅ All 6 endpoints appear in `/docs`
3. ✅ User can submit package request
4. ✅ Request appears in admin dashboard
5. ✅ Admin can approve/reject
6. ✅ User receives email notification
7. ✅ Package is assigned to organization
8. ✅ User gets access to features

---

## 📞 **SUPPORT:**

If you encounter issues:

1. Check server logs: `tail -f logs/app.log`
2. Check database logs: `tail -f /var/log/postgresql/postgresql.log`
3. Check email logs: Look for SMTP errors
4. Verify environment variables: `printenv | grep SMTP`

---

## 🎉 **YOU'RE READY!**

**Everything is set up and ready to deploy!**

Just run:
```bash
alembic upgrade head
uvicorn app.main:app --reload
```

Then test the frontend! 🚀

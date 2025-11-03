# 🔍 Check Render Logs - Debugging Steps

Since FRONTEND_URL is correctly set, the issue is likely:
1. Tokens not being saved to database
2. Emails not being sent
3. SMTP configuration issue
4. Database transaction failing

## Steps to Debug on Render

### 1. Check Recent Logs
Go to: Render Dashboard → oyi-backend-v2r6 → Logs

### 2. Create a Test User
Register with: `test-$(date +%s)@example.com`

### 3. Look for These Log Patterns

#### ✅ SUCCESSFUL Registration Flow:
```
🎫 CREATING VERIFICATION TOKEN
📝 Generated token: <uuid>
✅ Token saved to database
   Token ID: <number>
   User Email: test@example.com
📧 Verification URL that will be sent:
   https://oyi-frontend-v2r6.onrender.com/verify-email?token=<uuid>
✅ Verification email sent successfully to test@example.com
```

#### ❌ FAILED - Token Not Saved:
```
🎫 CREATING VERIFICATION TOKEN
📝 Generated token: <uuid>
ERROR: <database error>
```

#### ❌ FAILED - Email Not Sent:
```
✅ Token saved to database
❌ Failed to send verification email to test@example.com
```

### 4. Common Issues to Check

**A. Database Connection**
- Look for: `psycopg2.OperationalError` or `connection refused`
- Solution: Check DATABASE_URL in Render

**B. SMTP Authentication**
- Look for: `SMTPAuthenticationError` or `authentication failed`
- Solution: Check SYSTEM_SMTP_* credentials in Render

**C. Transaction Rollback**
- Look for: `Registration error:` followed by exception
- Solution: Check database constraints or validation errors

**D. Email Service Timeout**
- Look for: `timeout` in email sending
- Solution: Check SMTP host/port settings

## Quick Diagnostic Commands

Run these in Render Shell (if available) or locally:

```bash
# Check if tokens are being created
python -c "
from app.core.database import get_db
from app.models.verification import VerificationToken
from datetime import datetime, timedelta, timezone

db = next(get_db())
recent = db.query(VerificationToken).order_by(VerificationToken.created_at.desc()).limit(5).all()
for t in recent:
    print(f'{t.created_at} - {t.user_id} - {t.token[:8]}...')
"

# Check SMTP configuration
python -c "
from app.core.config import settings
print(f'SMTP Host: {settings.SYSTEM_SMTP_HOST}')
print(f'SMTP Port: {settings.SYSTEM_SMTP_PORT}')
print(f'SMTP User: {settings.SYSTEM_SMTP_USERNAME}')
print(f'SMTP TLS: {settings.SYSTEM_SMTP_USE_TLS}')
"
```

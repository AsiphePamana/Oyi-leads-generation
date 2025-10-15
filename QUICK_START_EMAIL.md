# 🚀 Quick Start: Email Infrastructure

Get email sending working in **5 minutes**!

---

## ✅ Prerequisites

- [x] Redis installed and running
- [x] Python virtual environment activated
- [x] Backend dependencies installed

---

## 📝 Step-by-Step Setup

### **Step 1: Configure SMTP (2 minutes)**

#### **Option A: Interactive Configuration** (Recommended)
```bash
./configure_email.sh
```

Follow the prompts to configure Gmail, SendGrid, or custom SMTP.

#### **Option B: Manual Configuration**

Edit `.env` file:

```env
# For Gmail (Testing)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password  # Get from https://myaccount.google.com/apppasswords
SMTP_USE_TLS=true
SMTP_USE_SSL=false

EMAIL_FROM_ADDRESS=your-email@gmail.com
EMAIL_FROM_NAME=Oyi Lead Generator
EMAIL_REPLY_TO=your-email@gmail.com

EMAIL_RATE_LIMIT_PER_MINUTE=10
EMAIL_RATE_LIMIT_PER_HOUR=100
EMAIL_RATE_LIMIT_PER_DAY=500
```

**Gmail Setup:**
1. Enable 2FA: https://myaccount.google.com/security
2. Generate App Password: https://myaccount.google.com/apppasswords
3. Use App Password in `SMTP_PASSWORD`

---

### **Step 2: Test Configuration (1 minute)**

```bash
source venv/bin/activate
python test_email_infrastructure.py
```

**Expected Output:**
```
✓ PASS  Redis
✓ PASS  Smtp Config
✓ PASS  Smtp Connection
✓ PASS  Email Service

🎉 All tests passed!
```

---

### **Step 3: Start Services (2 minutes)**

Open **4 terminal windows**:

#### **Terminal 1: Backend**
```bash
cd ~/Documents/Development/Oyi\ Lead\ Generation/Oyi-backend/Oyi-leads-generation
source venv/bin/activate
uvicorn app.main:app --reload
```

#### **Terminal 2: Celery Worker**
```bash
cd ~/Documents/Development/Oyi\ Lead\ Generation/Oyi-backend/Oyi-leads-generation
source venv/bin/activate
python celery_worker.py
```

#### **Terminal 3: Celery Beat** (Optional - for scheduled tasks)
```bash
cd ~/Documents/Development/Oyi\ Lead\ Generation/Oyi-backend/Oyi-leads-generation
source venv/bin/activate
python celery_beat.py
```

#### **Terminal 4: Frontend** (Optional)
```bash
cd ~/Documents/Development/Oyi\ Lead\ Generation/Oyi-backend/Oyi-leads-generation/frontend
npm run dev
```

---

### **Step 4: Send Test Email**

Create `test_send_email.py`:

```python
#!/usr/bin/env python3
from app.services.email_service import email_service

# Send test email
result = email_service.send_email_sync(
    to_email="your-email@example.com",  # Change this!
    to_name="Test User",
    subject="🎉 Test Email from Oyi",
    html_content="""
        <html>
        <body>
            <h1>Hello!</h1>
            <p>This is a test email from Oyi Lead Generator.</p>
            <p>If you received this, your email infrastructure is working! 🚀</p>
        </body>
        </html>
    """,
    text_content="Hello! This is a test email from Oyi Lead Generator."
)

print(f"Success: {result['success']}")
if result['success']:
    print(f"✓ Email sent at {result['timestamp']}")
else:
    print(f"✗ Error: {result['error']}")
```

Run it:
```bash
source venv/bin/activate
python test_send_email.py
```

---

## ✅ Verification Checklist

- [ ] Redis is running (`redis-cli ping` returns `PONG`)
- [ ] SMTP configured in `.env`
- [ ] Infrastructure test passes (5/5)
- [ ] Backend is running (port 8000)
- [ ] Celery worker is running
- [ ] Test email sent successfully
- [ ] Test email received

---

## 🎯 What's Next?

### **Create Email Templates**

1. Login to the app: http://localhost:3000
2. Go to **Campaigns** → **Email Templates**
3. Create your first template:

```html
<html>
<body>
  <h1>Hi {{ first_name }}!</h1>
  
  <p>I'm {{ sender_full_name }} from {{ organization_name }}.</p>
  
  <p>I'd love to connect with you about {{ company }}.</p>
  
  <p>Best regards,<br>
  {{ sender_full_name }}</p>
  
  <hr>
  <small><a href="{{ unsubscribe_link }}">Unsubscribe</a></small>
</body>
</html>
```

### **Create Your First Campaign**

1. Go to **Campaigns** → **Create Campaign**
2. Select leads to target
3. Choose email template
4. Schedule or send immediately
5. Monitor results in real-time

---

## 🐛 Troubleshooting

### **Problem: SMTP Authentication Failed**

```
✗ SMTP connection failed: (535, 'Username and Password not accepted')
```

**Solution:**
- Gmail: Use App Password, not account password
- Enable 2FA first
- Generate new App Password: https://myaccount.google.com/apppasswords

---

### **Problem: Celery Worker Not Starting**

```
⚠️  No active Celery workers found
```

**Solution:**
```bash
# Check Redis
redis-cli ping

# Start worker with verbose logging
celery -A app.core.celery_app worker --loglevel=info
```

---

### **Problem: Connection Refused**

```
Connection refused to smtp.gmail.com:587
```

**Solution:**
- Check firewall settings
- Verify SMTP_HOST and SMTP_PORT in `.env`
- Test: `telnet smtp.gmail.com 587`

---

## 📊 Monitor Your System

### **Celery Flower (Web UI)**

```bash
pip install flower
celery -A app.core.celery_app flower
```

Access at: http://localhost:5555

**Features:**
- Real-time task monitoring
- Worker status
- Task history
- Performance metrics

---

## 🎉 Success!

If you've completed all steps, you now have:

✅ Working email infrastructure  
✅ SMTP configured and tested  
✅ Celery workers processing tasks  
✅ Email templates with variables  
✅ Campaign system ready  

**You can now send emails to your leads! 📧🚀**

---

## 📚 Additional Resources

- **Full Documentation:** `DAY_17_EMAIL_INFRASTRUCTURE_COMPLETE.md`
- **Setup Guide:** `SETUP_EMAIL_INFRASTRUCTURE.md`
- **Email Service Code:** `app/services/email_service.py`
- **Celery Tasks:** `app/workers/email_tasks.py`

---

## 💡 Tips

1. **Start Small:** Test with 1-2 emails first
2. **Monitor Rates:** Watch your sending limits
3. **Check Spam:** Ensure emails don't go to spam
4. **Warm Up:** Gradually increase sending volume
5. **Track Results:** Monitor open/click rates

---

**Need help?** Check the full documentation or troubleshooting guide.

**Ready to scale?** Consider upgrading to SendGrid or Mailgun for production.

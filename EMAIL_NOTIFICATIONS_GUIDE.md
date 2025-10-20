# Email Notifications System - Configuration Guide

## ✅ Current Status

**Email notifications ARE working** - they are currently in **MOCK/DEVELOPMENT MODE**.

All emails are being logged to the backend console instead of being sent to real email addresses.

---

## 📧 Email Notifications Implemented

### 1. **New Package Request** (User → Super Admin)
**Trigger:** When a user requests a package  
**Recipients:** All super admins  
**Subject:** `New Package Request: {package_name}`  
**Content:**
- User email
- Package name
- Request ID
- Link to admin dashboard

**Example Log:**
```
INFO:app.core.email:📧 MOCK EMAIL - Generic Email
INFO:app.core.email:   To: asiphe.pamana@sics.co.za
INFO:app.core.email:   Subject: New Package Request: Pro
INFO:app.core.email:   Body: 
                <h2>New Package Access Request</h2>
                <p>A user has requested access to a package:</p>
                <ul>
                    <li><strong>User:</strong> testuser@example.com</li>
                    <li><strong>Package:</strong> Pro</li>
                    <li><strong>Request ID:</strong> 2</li>
                </ul>
```

---

### 2. **Package Request Approved** (Super Admin → User)
**Trigger:** When super admin approves a package request  
**Recipients:** The user who requested the package  
**Subject:** `Package Request Approved: {package_name}`  
**Content:**
- Approval confirmation
- Package name
- Link to dashboard
- Support contact

**Example Log:**
```
INFO:app.core.email:📧 MOCK EMAIL - Generic Email
INFO:app.core.email:   To: testuser@example.com
INFO:app.core.email:   Subject: Package Request Approved: Pro
INFO:app.core.email:   Body: 
        <h2>Your Package Request Has Been Approved!</h2>
        <p>Great news! Your request for the <strong>Pro</strong> package has been approved.</p>
        <p>You now have access to all the features included in this package.</p>
```

---

### 3. **Package Request Rejected** (Super Admin → User)
**Trigger:** When super admin rejects a package request  
**Recipients:** The user who requested the package  
**Subject:** `Package Request Update: {package_name}`  
**Content:**
- Rejection notification
- Package name
- Support contact link

---

## 🔧 How to Enable Real Email Sending

The system is currently using **mock email service** for development. To send real emails, you need to configure an email service provider.

### Option 1: SMTP Configuration (Recommended for Development)

1. **Update User SMTP Settings** in the database or via API:
   ```sql
   UPDATE users 
   SET 
     smtp_host = 'smtp.gmail.com',
     smtp_port = 587,
     smtp_username = 'your-email@gmail.com',
     smtp_password = 'your-app-password',
     smtp_use_tls = true,
     email_from_address = 'your-email@gmail.com',
     email_from_name = 'Oyi Lead Generation'
   WHERE role = 'SUPER_ADMIN';
   ```

2. **For Gmail:**
   - Enable 2-Factor Authentication
   - Generate an App Password: https://myaccount.google.com/apppasswords
   - Use the app password in `smtp_password`

3. **Modify `app/core/email.py`** to use real SMTP:
   ```python
   import smtplib
   from email.mime.text import MIMEText
   from email.mime.multipart import MIMEMultipart
   
   def send_email(to_email: str, subject: str, body: str, from_email: Optional[str] = None) -> bool:
       """Send email using SMTP"""
       try:
           # Get SMTP settings from environment or database
           smtp_host = os.getenv('SMTP_HOST', 'smtp.gmail.com')
           smtp_port = int(os.getenv('SMTP_PORT', '587'))
           smtp_user = os.getenv('SMTP_USERNAME')
           smtp_pass = os.getenv('SMTP_PASSWORD')
           
           # Create message
           msg = MIMEMultipart('alternative')
           msg['Subject'] = subject
           msg['From'] = from_email or smtp_user
           msg['To'] = to_email
           
           # Add HTML body
           html_part = MIMEText(body, 'html')
           msg.attach(html_part)
           
           # Send email
           with smtplib.SMTP(smtp_host, smtp_port) as server:
               server.starttls()
               server.login(smtp_user, smtp_pass)
               server.send_message(msg)
           
           logger.info(f"✅ Email sent to {to_email}")
           return True
       except Exception as e:
           logger.error(f"❌ Failed to send email: {e}")
           return False
   ```

---

### Option 2: SendGrid (Recommended for Production)

1. **Install SendGrid:**
   ```bash
   pip install sendgrid
   ```

2. **Get API Key:**
   - Sign up at https://sendgrid.com
   - Create API key
   - Add to `.env`: `SENDGRID_API_KEY=your_key_here`

3. **Update `app/core/email.py`:**
   ```python
   from sendgrid import SendGridAPIClient
   from sendgrid.helpers.mail import Mail
   
   def send_email(to_email: str, subject: str, body: str, from_email: Optional[str] = None) -> bool:
       """Send email using SendGrid"""
       try:
           message = Mail(
               from_email=from_email or 'noreply@oyileads.com',
               to_emails=to_email,
               subject=subject,
               html_content=body
           )
           
           sg = SendGridAPIClient(os.getenv('SENDGRID_API_KEY'))
           response = sg.send(message)
           
           logger.info(f"✅ Email sent to {to_email} (Status: {response.status_code})")
           return True
       except Exception as e:
           logger.error(f"❌ Failed to send email: {e}")
           return False
   ```

---

### Option 3: AWS SES (Recommended for Production)

1. **Install boto3:**
   ```bash
   pip install boto3
   ```

2. **Configure AWS credentials**

3. **Update `app/core/email.py`:**
   ```python
   import boto3
   from botocore.exceptions import ClientError
   
   def send_email(to_email: str, subject: str, body: str, from_email: Optional[str] = None) -> bool:
       """Send email using AWS SES"""
       try:
           client = boto3.client('ses', region_name='us-east-1')
           
           response = client.send_email(
               Source=from_email or 'noreply@oyileads.com',
               Destination={'ToAddresses': [to_email]},
               Message={
                   'Subject': {'Data': subject},
                   'Body': {'Html': {'Data': body}}
               }
           )
           
           logger.info(f"✅ Email sent to {to_email} (MessageId: {response['MessageId']})")
           return True
       except ClientError as e:
           logger.error(f"❌ Failed to send email: {e}")
           return False
   ```

---

## 🧪 Testing Email Notifications

### Test 1: New Package Request Email
```bash
# 1. Login as regular user
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"testuser@example.com","password":"password123"}'

# 2. Create package request
curl -X POST http://localhost:8000/api/v1/package-requests \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"package_id": 2}'

# 3. Check logs for email to super admins
tail -f logs/backend_v2.log | grep "MOCK EMAIL"
```

### Test 2: Approval Email
```bash
# 1. Login as super admin
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"asiphe.pamana@sics.co.za","password":"SuperAdmin@2025"}'

# 2. Approve request
curl -X POST http://localhost:8000/api/v1/super-admin/package-requests/1/approve \
  -H "Authorization: Bearer ADMIN_TOKEN"

# 3. Check logs for email to user
tail -f logs/backend_v2.log | grep "MOCK EMAIL"
```

---

## 📋 Email Notification Flow

```
User Requests Package
         ↓
Background Task Triggered
         ↓
notify_super_admins_new_request()
         ↓
Queries all users with role = "super_admin"
         ↓
Sends email to each super admin
         ↓
✅ Super admins receive notification


Super Admin Approves Request
         ↓
Background Task Triggered
         ↓
send_approval_email()
         ↓
Sends email to user
         ↓
✅ User receives approval notification
```

---

## 🔍 Troubleshooting

### Emails not appearing in logs?
1. Check backend is running: `curl http://localhost:8000/health`
2. Check logs: `tail -f logs/backend_v2.log`
3. Verify background tasks are running

### Want to disable email notifications?
Set user preference in database:
```sql
UPDATE users 
SET email_notifications = false 
WHERE email = 'user@example.com';
```

### Want to test with real emails in development?
1. Use a service like Mailtrap.io (catches emails in development)
2. Configure SMTP settings to point to Mailtrap
3. All emails will be caught and viewable in Mailtrap inbox

---

## ✅ Summary

| Notification Type | Status | Recipients | Trigger |
|-------------------|--------|------------|---------|
| New Package Request | ✅ Working (Mock) | Super Admins | User creates request |
| Request Approved | ✅ Working (Mock) | User | Admin approves |
| Request Rejected | ✅ Working (Mock) | User | Admin rejects |

**Current Mode:** MOCK/DEVELOPMENT (emails logged, not sent)  
**To Enable Real Emails:** Configure SMTP, SendGrid, or AWS SES as shown above

---

**Last Updated:** October 20, 2025

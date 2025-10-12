# 📧 Email Infrastructure Setup Guide

This guide covers setting up the email infrastructure for the Oyi Lead Generator, including SMTP configuration, Celery task queue, and Redis.

## 🛠️ Prerequisites

### Required Services
1. **Redis Server** - For Celery task queue and rate limiting
2. **SMTP Email Service** - Gmail, SendGrid, Mailgun, etc.
3. **PostgreSQL** - Already configured

## 📦 Installation Steps

### 1. Install Dependencies

```bash
# Install new Python packages
pip install -r requirements.txt
```

### 2. Install and Start Redis

#### Windows (using Chocolatey):
```bash
choco install redis-64
redis-server
```

#### Windows (using WSL):
```bash
sudo apt update
sudo apt install redis-server
sudo service redis-server start
```

#### macOS:
```bash
brew install redis
brew services start redis
```

#### Linux:
```bash
sudo apt update
sudo apt install redis-server
sudo systemctl start redis-server
sudo systemctl enable redis-server
```

### 3. Configure Environment Variables

Update your `.env` file with email settings:

```env
# Redis Configuration
REDIS_URL=redis://localhost:6379/0

# SMTP Configuration (Gmail example)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password  # Use App Password for Gmail
SMTP_USE_TLS=true
SMTP_USE_SSL=false

# Email Settings
EMAIL_FROM_NAME=Oyi Lead Generator
EMAIL_FROM_ADDRESS=your-email@gmail.com
EMAIL_REPLY_TO=your-email@gmail.com

# Rate Limiting
EMAIL_RATE_LIMIT_PER_MINUTE=30
EMAIL_RATE_LIMIT_PER_HOUR=500
EMAIL_RATE_LIMIT_PER_DAY=2000

# Tracking
EMAIL_TRACKING_DOMAIN=localhost:8000
EMAIL_TRACKING_ENABLED=true
```

### 4. Gmail App Password Setup (if using Gmail)

1. Enable 2-Factor Authentication on your Google account
2. Go to Google Account settings → Security → App passwords
3. Generate an app password for "Mail"
4. Use this app password in `SMTP_PASSWORD`

## 🚀 Starting the Services

### 1. Start Redis (if not already running)
```bash
redis-server
```

### 2. Start the Main Application
```bash
# Terminal 1 - FastAPI Backend
uvicorn app.main:app --reload --port 8000
```

### 3. Start Celery Worker
```bash
# Terminal 2 - Celery Worker
python celery_worker.py
```

### 4. Start Celery Beat (Scheduler)
```bash
# Terminal 3 - Celery Beat
python celery_beat.py
```

## 🧪 Testing the Setup

### 1. Test Redis Connection
```bash
redis-cli ping
# Should return: PONG
```

### 2. Test Email Configuration
Use the test endpoint once the API is running:
```bash
curl -X POST "http://localhost:8000/api/v1/email/test-config" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

### 3. Monitor Celery Tasks
```bash
# In another terminal, monitor Celery
celery -A app.core.celery_app flower
# Access web interface at: http://localhost:5555
```

## 📊 Monitoring and Logs

### Celery Monitoring
- **Flower**: Web-based monitoring tool
- **Redis CLI**: Monitor Redis operations
- **Application Logs**: Check FastAPI logs for email events

### Key Metrics to Monitor
- Email send success rate
- Queue length and processing time
- Rate limit usage
- Redis memory usage

## 🔧 Configuration Options

### SMTP Providers

#### Gmail
```env
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USE_TLS=true
```

#### SendGrid
```env
SMTP_HOST=smtp.sendgrid.net
SMTP_PORT=587
SMTP_USERNAME=apikey
SMTP_PASSWORD=your-sendgrid-api-key
SMTP_USE_TLS=true
```

#### Mailgun
```env
SMTP_HOST=smtp.mailgun.org
SMTP_PORT=587
SMTP_USERNAME=your-mailgun-username
SMTP_PASSWORD=your-mailgun-password
SMTP_USE_TLS=true
```

### Rate Limiting Customization
Adjust limits based on your email provider:

```env
# Conservative limits (Gmail)
EMAIL_RATE_LIMIT_PER_MINUTE=10
EMAIL_RATE_LIMIT_PER_HOUR=100
EMAIL_RATE_LIMIT_PER_DAY=500

# Higher limits (SendGrid/Mailgun)
EMAIL_RATE_LIMIT_PER_MINUTE=50
EMAIL_RATE_LIMIT_PER_HOUR=1000
EMAIL_RATE_LIMIT_PER_DAY=5000
```

## 🚨 Troubleshooting

### Common Issues

#### Redis Connection Failed
```bash
# Check if Redis is running
redis-cli ping

# Start Redis if not running
redis-server
```

#### SMTP Authentication Failed
- Verify credentials in `.env` file
- For Gmail, ensure you're using an App Password
- Check if 2FA is enabled (required for Gmail)

#### Celery Worker Not Processing Tasks
```bash
# Check Celery worker logs
python celery_worker.py

# Verify Redis connection
redis-cli monitor
```

#### Email Tracking Not Working
- Ensure `EMAIL_TRACKING_DOMAIN` matches your domain
- Check if tracking endpoints are accessible
- Verify `EMAIL_TRACKING_ENABLED=true`

### Log Locations
- **FastAPI**: Console output or configured log file
- **Celery Worker**: Console output with task details
- **Redis**: Redis log file or console output

## 🔐 Security Considerations

### Email Security
- Use App Passwords instead of account passwords
- Enable TLS/SSL for SMTP connections
- Rotate SMTP credentials regularly

### Rate Limiting
- Monitor usage to prevent provider limits
- Implement organization-specific limits
- Set up alerts for limit breaches

### Data Privacy
- Ensure email content complies with regulations
- Implement unsubscribe mechanisms
- Log email activities for audit purposes

## 📈 Performance Optimization

### Celery Configuration
- Adjust worker concurrency based on server capacity
- Use separate queues for different task types
- Monitor task execution times

### Redis Optimization
- Configure Redis memory limits
- Set up Redis persistence if needed
- Monitor Redis performance metrics

### Email Delivery
- Implement retry logic for failed sends
- Use batch processing for large campaigns
- Monitor delivery rates and bounce handling

## 🎯 Next Steps

After completing the email infrastructure setup:

1. **Test Email Sending** - Send test emails to verify configuration
2. **Create Email Templates** - Set up default email templates
3. **Configure Campaigns** - Create and test email campaigns
4. **Monitor Performance** - Set up monitoring and alerting
5. **Scale as Needed** - Adjust limits and resources based on usage

The email infrastructure is now ready to support the campaign management system! 🚀

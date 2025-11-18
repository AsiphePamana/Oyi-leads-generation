# Database Configuration
DATABASE_URL=postgresql://postgres:changeme@localhost:5432/oyi_leads
POSTGRES_DB=oyi_leads
POSTGRES_USER=postgres
POSTGRES_PASSWORD=changeme

# Redis Configuration
REDIS_URL=redis://:changeme@localhost:6379/0
REDIS_PASSWORD=changeme

# JWT Configuration
SECRET_KEY=your-super-secret-jwt-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440

# API Configuration
API_V1_STR=/api/v1
PROJECT_NAME=Oyi Lead Generation
VERSION=1.0.0
DESCRIPTION=Lead Generation and Management Platform

# CORS Configuration
BACKEND_CORS_ORIGINS=["http://localhost:3000","http://localhost:8080","http://localhost:8000","https://localhost:3000","https://localhost:8080","https://localhost:8000"]

# Email Configuration (Optional)
SMTP_TLS=True
SMTP_PORT=587
SMTP_HOST=smtp.gmail.com
SMTP_USER=
SMTP_PASSWORD=

# File Upload Configuration
MAX_FILE_SIZE=10485760  # 10MB
UPLOAD_DIR=./uploads

# Logging Configuration
LOG_LEVEL=INFO
LOG_FILE=./logs/app.log

# Environment
ENVIRONMENT=development

# Celery Configuration
CELERY_BROKER_URL=redis://:changeme@localhost:6379/0
CELERY_RESULT_BACKEND=redis://:changeme@localhost:6379/0

# Security
SECURE_COOKIES=False
HTTPS_ONLY=False

# Rate Limiting
RATE_LIMIT_ENABLED=True
RATE_LIMIT_REQUESTS=100
RATE_LIMIT_PERIOD=60

# Session Configuration (for our fixes)
SESSION_TIMEOUT=86400  # 24 hours in seconds
SESSION_REFRESH_ENABLED=True
KEEPALIVE_INTERVAL=600  # 10 minutes in seconds

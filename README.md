# Oyi Lead Generator - Backend

A powerful AI-driven lead generation and email campaign management system.

## Features

- **Lead Management**: Manual entry, CSV import, and intelligent lead scoring
- **Email Campaigns**: Automated email sequences with AI-generated content
- **Response Analysis**: AI-powered response classification and sentiment analysis
- **Team Management**: Role-based access control (Super Admin, Admin, Member)
- **Analytics**: Comprehensive campaign and lead analytics

## Tech Stack

- **Backend**: FastAPI, Python 3.13+
- **Database**: PostgreSQL with SQLAlchemy ORM
- **Authentication**: JWT-based authentication
- **Task Queue**: Celery with Redis
- **AI Integration**: OpenAI GPT-4 / Anthropic Claude
- **Email**: SMTP with tracking capabilities

## Setup

1. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Setup environment variables:
```bash
cp .env.example .env
# Edit .env with your configuration
```

4. Run database migrations:
```bash
alembic upgrade head
```

5. Start the development server:
```bash
uvicorn app.main:app --reload
```

## API Documentation

Once running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Project Structure

```
app/
├── main.py              # FastAPI application entry point
├── core/                # Core functionality
│   ├── config.py        # Configuration settings
│   ├── database.py      # Database connection
│   └── security.py      # Authentication & security
├── api/                 # API routes
│   └── v1/              # API version 1
├── models/              # SQLAlchemy models
├── schemas/             # Pydantic schemas
├── services/            # Business logic
└── workers/             # Celery tasks
```

## Development

This project follows a phased development approach:
- Phase 1: Project Setup & Foundation
- Phase 2: Core Lead Management
- Phase 3: Email Campaign System
- Phase 4: AI Integration
- Phase 5: Admin & Super Admin Features

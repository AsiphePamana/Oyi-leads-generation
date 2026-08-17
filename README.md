# 🚀 Oyi Lead Generator

A powerful AI-driven lead generation and email campaign management system with comprehensive multi-format import capabilities.

## ✨ Features

### 🎯 Lead Management
- **Manual Lead Entry**: Comprehensive forms with validation
- **Multi-Format Import**: CSV, Excel (.xlsx/.xls), and PDF support
- **Intelligent Lead Scoring**: 0-100 scoring system with hot lead detection
- **Advanced Filtering**: Search by status, priority, score, dates, and text
- **Bulk Operations**: Update multiple leads simultaneously
- **Notes & Activities**: Track all interactions and communications

### 📊 Import System
- **Smart File Parsing**: Automatic field detection and mapping
- **Data Validation**: Comprehensive error checking and reporting
- **Progress Tracking**: Real-time import progress with statistics
- **Duplicate Detection**: Skip existing leads based on email
- **Background Processing**: Non-blocking imports for large datasets
- **Data Export & Reporting:**
  - **JSON Export** for API consumption and integration
  - **CSV Export** for basic spreadsheet analysis
  - **Excel Export (.xlsx)** for advanced spreadsheet analysis with multiple sheets, formatting, and charts
  - **PDF Export** for professional reports and presentations with executive summaries
  - **Comprehensive Data** including all analytics components
  - **Flexible Time Periods** (7, 30, 90, 365 days)
  - **Organization Filtering** for multi-tenant analytics
  - **Structured Export Data** with formatting information for frontend processing

### 👥 Team Management
- **Role-Based Access Control**: Super Admin, Admin, Member roles
- **Organization Management**: Multi-tenant architecture
- **Team Hierarchy**: Organize users into teams with permissions
- **User Invitations**: Email-based invitation system

### 🔐 Security & Authentication
- **JWT-based Authentication**: Secure token-based auth
- **Password Security**: Bcrypt hashing with salt
- **Email Verification**: Account verification system
- **Permission System**: Granular access control

This repository contains the **backend only**. The frontend is maintained in a separate repository.

## 🛠️ Tech Stack

- **Framework**: FastAPI, Python 3.11+
- **Database**: PostgreSQL with SQLAlchemy ORM
- **Authentication**: JWT with bcrypt password hashing
- **File Processing**: pandas, openpyxl, PyPDF2, pdfplumber
- **Task Queue**: Celery with Redis
- **AI Integration**: OpenAI GPT-4

## 🚀 Quick Start

### Backend Setup

1. **Create virtual environment:**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Setup environment variables:**
```bash
cp .env.example .env
# Edit .env with your database and other configurations
```

4. **Run database migrations:**
```bash
alembic upgrade head
```

5. **Start the backend server:**
```bash
uvicorn app.main:app --reload
```

### 🌐 Access the Application

- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

For the frontend, see its own repository.

### ⚙️ Background Workers (required for email)

Campaign sending is entirely asynchronous. The API only enqueues work: it
writes the `EmailSend` rows and hands the batches to Celery. **With no worker
running, campaigns sit at `running` forever and no email is ever sent** — the
API returns success either way, so this failure is silent.

Three roles run from the same image, selected by `PROCESS_TYPE` (see
`start.sh`):

| `PROCESS_TYPE` | Process | Needed for |
|---|---|---|
| `web` (default) | Uvicorn + `alembic upgrade head` | the API; the only role that migrates |
| `worker` | Celery worker | actually sending queued email |
| `beat` | Celery scheduler | scheduled campaigns, follow-ups, stats |

Locally, `docker-compose up` starts all three. On a Dockerfile-based host
(Coolify, Render, Railway), deploy the **same image three times** and set
`PROCESS_TYPE` per service; every role needs the same `DATABASE_URL` and
`REDIS_URL`. Run exactly one `beat` — a second instance double-fires every
scheduled task.

Queue names are defined once, in `app/workers/celery_app.py`. The worker's
`--queues` list must match the routes there: a task routed to a queue nobody
consumes is accepted by the broker and then waits forever, which is
indistinguishable from a task that is merely slow. To check what a running
worker actually consumes:

```bash
celery -A app.workers.celery_app inspect active_queues
```

## API Documentation

Once running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 📁 Project Structure

```
oyi-leads-generation/ (backend)
├── app/
│   ├── main.py              # FastAPI application entry point
│   ├── core/                # Core functionality
│   │   ├── config.py        # Configuration settings
│   │   ├── database.py      # Database connection
│   │   └── security.py      # Authentication & security
│   ├── api/                 # API routes
│   ├── models/              # SQLAlchemy models
│   ├── schemas/             # Pydantic schemas
│   ├── services/            # Business logic
│   └── workers/             # Celery tasks
├── migrations/               # Alembic database migrations
├── tests/                     # Pytest test suite
├── requirements.txt          # Python dependencies
├── alembic.ini               # Database migration config
├── Dockerfile
├── docker-compose.yml
└── start.sh                  # Container entrypoint (migrations + uvicorn)
```

The frontend lives in its own repository and is not part of this codebase.

## 🚧 Development Phases

### ✅ Phase 1: Project Setup & Foundation (COMPLETED)
- Environment setup and project structure
- Backend foundation with FastAPI
- Database setup with PostgreSQL and SQLAlchemy
- JWT authentication system
- Role-based access control (Super Admin, Admin, Member)
- Frontend setup with React

### ✅ Phase 2: Core Lead Management (COMPLETED)
- Lead database models with relationships
- Complete CRUD API for leads
- Manual lead entry with comprehensive forms
- **Multi-format import system (CSV, Excel, PDF)**
- Advanced filtering and search capabilities
- Lead notes and activity tracking
- Bulk operations and statistics
- Professional UI/UX components

### 🔄 Phase 3: Email Campaign System (NEXT)
- Campaign and email template models
- Email sending infrastructure with Celery
- Email tracking (opens, clicks, responses)
- Batch email sending with quota enforcement
- Automated follow-up sequences

### 📋 Phase 4: AI Integration (PLANNED)
- AI service setup (OpenAI/Anthropic)
- AI-powered email generation
- Response analysis and classification
- Automated meeting scheduling
- Smart lead scoring and recommendations

### 🔧 Phase 5: Admin & Super Admin Features (PLANNED)
- Advanced admin dashboard
- Super admin system-wide controls
- User verification and onboarding
- Quota management system
- Comprehensive audit logging

## 🎯 Current Status: Phase 2 Complete

**✅ Completed Features:**
- Full-stack lead management system
- Multi-format import (CSV, Excel, PDF)
- Advanced filtering and search
- Real-time progress tracking
- Professional UI/UX
- Comprehensive API documentation

**🚀 Ready for Phase 3: Email Campaign System**

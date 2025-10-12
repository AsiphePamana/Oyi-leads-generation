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

## 🛠️ Tech Stack

### Backend
- **Framework**: FastAPI, Python 3.13+
- **Database**: PostgreSQL with SQLAlchemy ORM
- **Authentication**: JWT with bcrypt password hashing
- **File Processing**: pandas, openpyxl, PyPDF2, pdfplumber
- **Task Queue**: Celery with Redis (planned)
- **AI Integration**: OpenAI GPT-4 / Anthropic Claude (planned)

### Frontend
- **Framework**: React 18 with JavaScript
- **Styling**: Custom CSS with responsive design
- **State Management**: React hooks and context
- **HTTP Client**: Fetch API with custom service layer
- **File Upload**: Drag & drop interface with progress tracking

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

### Frontend Setup

1. **Navigate to frontend directory:**
```bash
cd frontend
```

2. **Install dependencies:**
```bash
npm install
```

3. **Start the development server:**
```bash
npm start
```

### 🌐 Access the Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## API Documentation

Once running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 📁 Project Structure

```
oyi-leads-generation/
├── 📁 backend/
│   ├── app/
│   │   ├── main.py              # FastAPI application entry point
│   │   ├── core/                # Core functionality
│   │   │   ├── config.py        # Configuration settings
│   │   │   ├── database.py      # Database connection
│   │   │   └── security.py      # Authentication & security
│   │   ├── api/                 # API routes
│   │   │   └── v1/              # API version 1
│   │   │       ├── leads.py     # Lead management endpoints
│   │   │       ├── import_leads.py # Multi-format import endpoints
│   │   │       ├── lead_sources.py # Lead source management
│   │   │       ├── lead_notes.py   # Notes and activities
│   │   │       ├── auth.py      # Authentication endpoints
│   │   │       ├── users.py     # User management
│   │   │       ├── organizations.py # Organization management
│   │   │       └── teams.py     # Team management
│   │   ├── models/              # SQLAlchemy models
│   │   │   ├── lead.py          # Lead model with relationships
│   │   │   ├── lead_source.py   # Lead source model
│   │   │   ├── lead_note.py     # Notes and activities models
│   │   │   ├── user.py          # User model
│   │   │   ├── organization.py  # Organization model
│   │   │   └── team.py          # Team model
│   │   ├── schemas/             # Pydantic schemas
│   │   ├── services/            # Business logic
│   │   │   ├── lead_service.py  # Lead management service
│   │   │   ├── file_parser_service.py # Multi-format file parsing
│   │   │   └── lead_source_service.py # Lead source service
│   │   └── workers/             # Celery tasks (planned)
│   ├── migrations/              # Alembic database migrations
│   ├── requirements.txt         # Python dependencies
│   └── alembic.ini             # Database migration config
├── 📁 frontend/
│   ├── public/                  # Static files
│   ├── src/
│   │   ├── components/          # React components
│   │   │   └── leads/           # Lead management components
│   │   │       ├── LeadForm.js  # Lead creation/editing form
│   │   │       ├── LeadList.js  # Lead listing with filters
│   │   │       ├── LeadDetails.js # Lead detail view
│   │   │       └── ImportLeads.js # Multi-format import wizard
│   │   ├── pages/               # Page components
│   │   │   └── Leads.js         # Main leads page
│   │   ├── services/            # API service layer
│   │   │   └── leadService.js   # Lead API calls
│   │   ├── App.js               # Main application component
│   │   └── index.css            # Global styles
│   ├── package.json             # Node.js dependencies
│   └── README.md                # Frontend documentation
└── README.md                    # This file
```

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

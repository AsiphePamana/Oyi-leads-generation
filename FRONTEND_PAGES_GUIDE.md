# 🎨 Frontend Pages Guide - All 26 Pages

## ✅ Correct Frontend Now Running

The **Vite + React + TypeScript** frontend is now running with all 26 pages!

---

## 📋 Complete Page List

### **1. Core Pages (6)**
1. **Dashboard** (`/`) - Main overview with stats
2. **Leads** (`/leads`) - Lead management and list
3. **Campaigns** (`/campaigns`) - Email campaign management
4. **Templates** (`/templates`) - Email template library
5. **Organizations** (`/organizations`) - Organization management
6. **Settings** (`/settings`) - User settings and preferences

### **2. Lead Management (4)**
7. **Lead Generation** (`/lead-generation`) - Automated lead scraping
8. **Manual Lead Entry** (`/manual-lead-entry`) - Add leads manually
9. **Target Market** (`/target-market`) - Define target markets
10. **Analytics** (`/analytics`) - Lead analytics and insights

### **3. Campaign Management (2)**
11. **Follow-Ups** (`/follow-ups`) - Automated follow-up sequences
12. **Meetings** (`/meetings`) - Meeting scheduling (Calendly integration)

### **4. Team Management (5)**
13. **Team Management** (`/team`) - Manage team members
14. **Team Invite** (`/team/invite`) - Invite team members
15. **Team Stats** (`/team/stats`) - Team performance stats
16. **Team Import/Export** (`/team/import-export`) - Bulk operations
17. **All Users** (`/users`) - View all users

### **5. Super Admin Pages (6)**
18. **Super Admin Dashboard** (`/super-admin`) - Admin overview
19. **System Stats** (`/super-admin/stats`) - System-wide statistics
20. **Package Management** (`/super-admin/packages`) - Manage pricing packages
21. **Package Requests** (`/super-admin/package-requests`) - Handle upgrade requests
22. **Trial Management** (`/super-admin/trials`) - Manage trial accounts
23. **Super Admin Invites** (`/super-admin/invites`) - Admin invitations

### **6. Subscription & Monitoring (3)**
24. **Packages** (`/packages`) - View available packages
25. **Pricing View** (`/pricing`) - Pricing plans
26. **API Usage Monitoring** (`/api-usage`) - Track API usage

---

## 🔌 Backend API Endpoints

All pages connect to these backend endpoints:

### **Authentication**
- `POST /api/v1/auth/register` - User registration
- `POST /api/v1/auth/login` - User login
- `GET /api/v1/auth/me` - Get current user

### **Leads**
- `GET /api/v1/leads` - List leads
- `POST /api/v1/leads` - Create lead
- `GET /api/v1/leads/{id}` - Get lead details
- `PUT /api/v1/leads/{id}` - Update lead
- `DELETE /api/v1/leads/{id}` - Delete lead
- `POST /api/v1/leads/import` - Import leads
- `POST /api/v1/leads/scrape` - Scrape leads (Google Places)

### **Campaigns**
- `GET /api/v1/campaigns` - List campaigns
- `POST /api/v1/campaigns` - Create campaign
- `GET /api/v1/campaigns/{id}` - Get campaign
- `PUT /api/v1/campaigns/{id}` - Update campaign
- `POST /api/v1/campaigns/{id}/start` - Start campaign
- `POST /api/v1/campaigns/{id}/pause` - Pause campaign

### **Templates**
- `GET /api/v1/templates` - List templates
- `POST /api/v1/templates` - Create template
- `GET /api/v1/templates/{id}` - Get template
- `PUT /api/v1/templates/{id}` - Update template

### **Organizations**
- `GET /api/v1/organizations` - List organizations
- `POST /api/v1/organizations` - Create organization
- `GET /api/v1/organizations/{id}` - Get organization
- `PUT /api/v1/organizations/{id}` - Update organization

### **Team Management**
- `GET /api/v1/teams` - List team members
- `POST /api/v1/teams/invite` - Invite member
- `GET /api/v1/teams/stats` - Team statistics

### **Super Admin**
- `GET /api/v1/admin/stats` - System statistics
- `GET /api/v1/admin/users` - All users
- `GET /api/v1/admin/packages` - Manage packages
- `POST /api/v1/admin/packages` - Create package

### **AI & Automation**
- `POST /api/v1/ai/generate-email` - Generate email with AI
- `POST /api/v1/ai/analyze-response` - Analyze email response
- `POST /api/v1/automation/schedule-followup` - Schedule follow-up

---

## 🎨 Frontend Tech Stack

- **Framework:** React 18 + TypeScript
- **Build Tool:** Vite
- **Styling:** Tailwind CSS
- **Routing:** React Router v6
- **State Management:** React Query (TanStack Query)
- **Forms:** React Hook Form
- **Icons:** Lucide React
- **HTTP Client:** Axios

---

## 🚀 Running the Frontend

### **Development:**
```bash
cd frontend
npm run dev
```

### **Production Build:**
```bash
cd frontend
npm run build
npm run preview
```

### **Access:**
- Development: http://localhost:3000
- Production: http://localhost:4173 (preview)

---

## 🔧 Frontend Configuration

### **Environment Variables (.env):**
```bash
VITE_API_URL=http://localhost:8000
VITE_WS_URL=ws://localhost:8000
```

### **API Base URL:**
All API calls use: `http://localhost:8000/api/v1`

---

## 📊 Page Features

### **Dashboard**
- Total leads, campaigns, emails sent
- Recent activity
- Quick actions
- Performance charts

### **Leads Page**
- Lead list with filters
- Search functionality
- Import/Export
- Bulk actions
- Lead scoring

### **Campaigns Page**
- Campaign list
- Create new campaign
- Campaign stats (open rate, click rate)
- Start/Pause/Stop controls

### **Templates Page**
- Email template library
- Template editor
- AI-powered template generation
- Template preview

### **Lead Generation**
- Google Places scraping
- Target market selection
- Industry filters
- Location-based search

### **Analytics**
- Lead conversion funnel
- Campaign performance
- Email engagement metrics
- ROI tracking

---

## 🔐 Authentication Flow

1. User visits frontend (http://localhost:3000)
2. Redirected to login if not authenticated
3. Login sends credentials to `/api/v1/auth/login`
4. Backend returns JWT token
5. Token stored in localStorage
6. All subsequent requests include token in Authorization header
7. Protected routes check for valid token

---

## 🎯 Next Steps

1. ✅ Frontend is running with all 26 pages
2. ✅ Backend API is connected
3. ⏳ Create test data (leads, campaigns)
4. ⏳ Configure API keys in .env
5. ⏳ Test all features end-to-end

---

## 🐛 Troubleshooting

### **If pages don't load:**
```bash
# Check if frontend is running
lsof -i:3000

# Check browser console for errors
# Check Network tab for API calls

# Restart frontend
pkill -f vite
cd frontend && npm run dev
```

### **If API calls fail:**
```bash
# Check backend is running
curl http://localhost:8000/health

# Check CORS settings in backend
# Check .env has correct API_URL
```

---

**All 26 pages are now available and connected to the backend!** 🎉

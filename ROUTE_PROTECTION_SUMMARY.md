# Route Protection Summary

## 🔒 Protected Routes (Require Approved Package)

These routes are **LOCKED** until the user has an approved package:

### Core Features
- ✅ `/dashboard` - Main dashboard
- ✅ `/leads` - Lead management
- ✅ `/leads/new` - Manual lead entry
- ✅ `/leads/generate` - AI lead generation

### Communication
- ✅ `/templates` - Email templates
- ✅ `/campaigns` - Campaign management
- ✅ `/followups` - Follow-up tracking
- ✅ `/meetings` - Meeting scheduler

### Team & Organization
- ✅ `/team` - Team management
- ✅ `/team/invite` - Team invitations
- ✅ `/team/stats` - Team statistics
- ✅ `/organizations` - Organization management

---

## 🔓 Open Routes (No Package Required)

These routes are **ACCESSIBLE** without a package:

### Authentication
- `/login` - Login page
- `/register` - Registration
- `/forgot-password` - Password reset
- `/reset-password` - Password reset confirmation

### Package Management
- `/packages` - Package selection page
- `/package-pending` - Pending approval page
- `/pricing` - Pricing view

### Settings
- `/settings` - User settings (users can update profile/password)

### Super Admin (No Package Check)
- `/super-admin/dashboard` - Admin dashboard
- `/super-admin/packages` - Package management
- `/super-admin/api-usage` - API usage monitoring
- `/super-admin/trials` - Trial management
- `/super-admin/invites` - Invitation management
- `/super-admin/stats` - System statistics
- `/super-admin/users` - User management
- `/super-admin/package-requests` - Package request approvals

---

## 🔄 User Flow

### 1. New User Registration
```
Register → Auto-create organization → Login → Redirect to /packages
```

### 2. Package Selection
```
/packages → Select package → Request created → Redirect to /package-pending
```

### 3. Waiting for Approval
```
/package-pending → Shows "Waiting for approval" message
                → Auto-refreshes every 30 seconds
                → Manual refresh button available
```

### 4. Super Admin Approval
```
Super admin logs in → /super-admin/package-requests → Approves request
                    → Organization gets package_id assigned
```

### 5. User Gets Access
```
User refreshes → /me endpoint returns has_approved_package: true
              → Can now access all protected routes
              → Features limited by package capabilities
```

---

## 🎯 ProtectedRoute Logic

The `ProtectedRoute` component checks:

1. **Is user logged in?**
   - No → Redirect to `/login`
   
2. **Does route require package?** (`requiresPackage` prop)
   - No → Allow access
   - Yes → Continue to step 3

3. **Does user need to select package?** (`requires_package_selection`)
   - Yes → Redirect to `/packages`
   
4. **Does user have pending request?** (`pending_package_request`)
   - Yes → Redirect to `/package-pending`
   
5. **Does user have approved package?** (`has_approved_package`)
   - No → Redirect to `/packages`
   - Yes → Allow access

---

## 📋 Package Features

Once approved, users can access features based on their package:

### Free Trial Package
- Google Maps Scraping
- 100 Leads/month
- 50 Emails/month
- 1 Team Member
- 2 Campaigns
- AI Email Generation

### Basic Package ($29.99/month)
- Google Maps Scraping
- Facebook Scraping
- 1,000 Leads/month
- 500 Emails/month
- 3 Team Members
- 10 Campaigns
- AI Email Generation
- AI Response Analysis

### Pro Package ($79.99/month)
- Google Maps Scraping
- LinkedIn Scraping
- 5,000 Leads/month
- 2,500 Emails/month
- 10 Team Members
- 50 Campaigns
- AI Email Generation
- AI Response Analysis
- AI Lead Scoring

---

## 🔧 Implementation Details

### Frontend
- **File:** `frontend/src/App.tsx`
- **Component:** `ProtectedRoute`
- **Props:** `requiresPackage` (boolean, default: true)

### Backend
- **Endpoint:** `/api/v1/auth/me`
- **Returns:** User data with package fields
  - `has_approved_package` (boolean)
  - `package` (object or null)
  - `pending_package_request` (object or null)
  - `requires_package_selection` (boolean)

### Database
- **Table:** `package_requests`
- **Status Enum:** `pending`, `approved`, `rejected`
- **Foreign Keys:** `user_id`, `package_id`, `reviewed_by`

---

## ✅ Testing Checklist

- [ ] New user can register
- [ ] New user redirected to `/packages` after login
- [ ] User can select a package
- [ ] User redirected to `/package-pending` after selection
- [ ] User cannot access protected routes without approval
- [ ] Super admin can see pending requests
- [ ] Super admin can approve/reject requests
- [ ] After approval, user can access protected routes
- [ ] User can only use features in their package
- [ ] Settings page accessible without package
- [ ] Super admin routes work without package

---

**Last Updated:** October 20, 2025

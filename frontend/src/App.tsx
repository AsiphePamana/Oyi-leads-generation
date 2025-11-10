import React, { Suspense, lazy } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from './contexts/AuthContext';
import { ProtectedRoute } from './components/auth/ProtectedRoute';

// Auth components (not lazy loaded - needed immediately)
import { LoginForm } from './components/auth/LoginForm';
import { RegisterForm } from './components/auth/RegisterForm';
import { ForgotPasswordForm } from './components/auth/ForgotPasswordForm';
import { ResetPasswordForm } from './components/auth/ResetPasswordForm';

// Loading component for lazy routes
const LoadingFallback = () => (
  <div className="flex items-center justify-center h-screen">
    <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-purple-600"></div>
  </div>
);

// Lazy load all page components for code splitting
const Dashboard = lazy(() => import('./pages/Dashboard').then(m => ({ default: m.Dashboard })));
const SuperAdminDashboard = lazy(() => import('./pages/SuperAdminDashboard').then(m => ({ default: m.SuperAdminDashboard })));
const PackageManagement = lazy(() => import('./pages/PackageManagement').then(m => ({ default: m.PackageManagement })));
const APIUsageMonitoring = lazy(() => import('./pages/APIUsageMonitoring').then(m => ({ default: m.APIUsageMonitoring })));
const TrialManagement = lazy(() => import('./pages/TrialManagement').then(m => ({ default: m.TrialManagement })));
const SuperAdminInvites = lazy(() => import('./pages/SuperAdminInvites').then(m => ({ default: m.SuperAdminInvites })));
const SystemStats = lazy(() => import('./pages/SystemStats').then(m => ({ default: m.SystemStats })));
const AllUsers = lazy(() => import('./pages/AllUsers').then(m => ({ default: m.AllUsers })));
const Leads = lazy(() => import('./pages/Leads').then(m => ({ default: m.Leads })));
const ManualLeadEntry = lazy(() => import('./pages/ManualLeadEntry').then(m => ({ default: m.ManualLeadEntry })));
const LeadGeneration = lazy(() => import('./pages/LeadGeneration').then(m => ({ default: m.LeadGeneration })));
const Templates = lazy(() => import('./pages/Templates').then(m => ({ default: m.Templates })));
const Campaigns = lazy(() => import('./pages/Campaigns').then(m => ({ default: m.Campaigns })));
const CampaignsEnhanced = lazy(() => import('./pages/CampaignsEnhanced').then(m => ({ default: m.default })));
const FollowUps = lazy(() => import('./pages/FollowUps').then(m => ({ default: m.FollowUps })));
const Meetings = lazy(() => import('./pages/Meetings').then(m => ({ default: m.Meetings })));
const TeamManagement = lazy(() => import('./pages/TeamManagement').then(m => ({ default: m.TeamManagement })));
const TeamInvite = lazy(() => import('./pages/TeamInvite').then(m => ({ default: m.TeamInvite })));
const TeamStats = lazy(() => import('./pages/TeamStats').then(m => ({ default: m.TeamStats })));
const Packages = lazy(() => import('./pages/Packages').then(m => ({ default: m.Packages })));
const PackagePending = lazy(() => import('./pages/PackagePending').then(m => ({ default: m.PackagePending })));
const PackageRequests = lazy(() => import('./pages/PackageRequests').then(m => ({ default: m.PackageRequests })));
const Settings = lazy(() => import('./pages/Settings').then(m => ({ default: m.Settings })));
const Organizations = lazy(() => import('./pages/Organizations').then(m => ({ default: m.Organizations })));
const PricingView = lazy(() => import('./pages/PricingView').then(m => ({ default: m.PricingView })));
const VerifyEmail = lazy(() => import('./pages/VerifyEmail').then(m => ({ default: m.default })));

function App() {
  return (
    <AuthProvider>
      <Router>
        <Suspense fallback={<LoadingFallback />}>
          <Routes>
          <Route path="/login" element={<LoginForm />} />
          <Route path="/register" element={<RegisterForm />} />
          <Route path="/forgot-password" element={<ForgotPasswordForm />} />
          <Route path="/reset-password" element={<ResetPasswordForm />} />
          <Route path="/verify-email" element={<VerifyEmail />} />
          
          {/* Package Selection & Pending Routes - No package required */}
          <Route
            path="/packages"
            element={
              <ProtectedRoute requiresPackage={false}>
                <Packages />
              </ProtectedRoute>
            }
          />
          
          <Route
            path="/package-pending"
            element={
              <ProtectedRoute requiresPackage={false}>
                <PackagePending />
              </ProtectedRoute>
            }
          />
          
          {/* Main Dashboard - Requires approved package */}
          <Route
            path="/dashboard"
            element={
              <ProtectedRoute requiresPackage={true}>
                <Dashboard />
              </ProtectedRoute>
            }
          />
          
          {/* Super Admin Routes - No package check for admins */}
          <Route
            path="/super-admin/dashboard"
            element={
              <ProtectedRoute requiresPackage={false}>
                <SuperAdminDashboard />
              </ProtectedRoute>
            }
          />
          
          <Route
            path="/super-admin/packages"
            element={
              <ProtectedRoute requiresPackage={false}>
                <PackageManagement />
              </ProtectedRoute>
            }
          />
          
          <Route
            path="/super-admin/api-usage"
            element={
              <ProtectedRoute requiresPackage={false}>
                <APIUsageMonitoring />
              </ProtectedRoute>
            }
          />
          
          <Route
            path="/super-admin/trials"
            element={
              <ProtectedRoute requiresPackage={false}>
                <TrialManagement />
              </ProtectedRoute>
            }
          />
          
          <Route
            path="/super-admin/invites"
            element={
              <ProtectedRoute requiresPackage={false}>
                <SuperAdminInvites />
              </ProtectedRoute>
            }
          />
          
          <Route
            path="/super-admin/stats"
            element={
              <ProtectedRoute requiresPackage={false}>
                <SystemStats />
              </ProtectedRoute>
            }
          />
          
          <Route
            path="/super-admin/users"
            element={
              <ProtectedRoute requiresPackage={false}>
                <AllUsers />
              </ProtectedRoute>
            }
          />
          
          <Route
            path="/super-admin/package-requests"
            element={
              <ProtectedRoute requiresPackage={false}>
                <PackageRequests />
              </ProtectedRoute>
            }
          />
          
          <Route
            path="/packages"
            element={
              <ProtectedRoute requiresPackage={false}>
                <Packages />
              </ProtectedRoute>
            }
          />
          
          <Route
            path="/leads"
            element={
              <ProtectedRoute requiresPackage={true}>
                <Leads />
              </ProtectedRoute>
            }
          />
          
          <Route
            path="/leads/new"
            element={
              <ProtectedRoute requiresPackage={true}>
                <ManualLeadEntry />
              </ProtectedRoute>
            }
          />
          
          <Route
            path="/leads/generate"
            element={
              <ProtectedRoute requiresPackage={true}>
                <LeadGeneration />
              </ProtectedRoute>
            }
          />
          
          <Route
            path="/templates"
            element={
              <ProtectedRoute requiresPackage={true}>
                <Templates />
              </ProtectedRoute>
            }
          />
          
          <Route
            path="/campaigns"
            element={
              <ProtectedRoute requiresPackage={true}>
                <CampaignsEnhanced />
              </ProtectedRoute>
            }
          />
          
          <Route
            path="/followups"
            element={
              <ProtectedRoute requiresPackage={true}>
                <FollowUps />
              </ProtectedRoute>
            }
          />
          
          <Route
            path="/meetings"
            element={
              <ProtectedRoute requiresPackage={true}>
                <Meetings />
              </ProtectedRoute>
            }
          />
          
          <Route
            path="/team"
            element={
              <ProtectedRoute requiresPackage={true}>
                <TeamManagement />
              </ProtectedRoute>
            }
          />
          
          <Route
            path="/team/invite"
            element={
              <ProtectedRoute requiresPackage={true}>
                <TeamInvite />
              </ProtectedRoute>
            }
          />
          
          <Route
            path="/team/stats"
            element={
              <ProtectedRoute requiresPackage={true}>
                <TeamStats />
              </ProtectedRoute>
            }
          />
          
          <Route
            path="/settings"
            element={
              <ProtectedRoute requiresPackage={false}>
                <Settings />
              </ProtectedRoute>
            }
          />
          
          <Route
            path="/organizations"
            element={
              <ProtectedRoute requiresPackage={true}>
                <Organizations />
              </ProtectedRoute>
            }
          />
          
          <Route
            path="/pricing"
            element={
              <ProtectedRoute requiresPackage={false}>
                <PricingView />
              </ProtectedRoute>
            }
          />
          
          <Route path="/" element={<Navigate to="/dashboard" replace />} />
          <Route path="*" element={<Navigate to="/dashboard" replace />} />
          </Routes>
        </Suspense>
      </Router>
    </AuthProvider>
  );
}

export default App;

import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from './contexts/AuthContext';
import { ProtectedRoute } from './components/auth/ProtectedRoute';
import { LoginForm } from './components/auth/LoginForm';
import { RegisterForm } from './components/auth/RegisterForm';
import { ForgotPasswordForm } from './components/auth/ForgotPasswordForm';
import { ResetPasswordForm } from './components/auth/ResetPasswordForm';
import { Dashboard } from './pages/Dashboard';
import { SuperAdminDashboard } from './pages/SuperAdminDashboard';
import { PackageManagement } from './pages/PackageManagement';
import { APIUsageMonitoring } from './pages/APIUsageMonitoring';
import { TrialManagement } from './pages/TrialManagement';
import { SuperAdminInvites } from './pages/SuperAdminInvites';
import { SystemStats } from './pages/SystemStats';
import { AllUsers } from './pages/AllUsers';
import { Leads } from './pages/Leads';
import { ManualLeadEntry } from './pages/ManualLeadEntry';
import { LeadGeneration } from './pages/LeadGeneration';
import { Templates } from './pages/Templates';
import { Campaigns } from './pages/Campaigns';
import CampaignsEnhanced from './pages/CampaignsEnhanced';
import { FollowUps } from './pages/FollowUps';
import { Meetings } from './pages/Meetings';
import { TeamManagement } from './pages/TeamManagement';
import { TeamInvite } from './pages/TeamInvite';
import { TeamStats } from './pages/TeamStats';
import { Packages } from './pages/Packages';
import { PackagePending } from './pages/PackagePending';
import { PackageRequests } from './pages/PackageRequests';
import { Settings } from './pages/Settings';
import { Organizations } from './pages/Organizations';
import { PricingView } from './pages/PricingView';
import VerifyEmail from './pages/VerifyEmail';

function App() {
  return (
    <AuthProvider>
      <Router>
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
      </Router>
    </AuthProvider>
  );
}

export default App;

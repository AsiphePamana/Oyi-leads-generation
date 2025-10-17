import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from './contexts/AuthContext';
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
import { FollowUps } from './pages/FollowUps';
import { Meetings } from './pages/Meetings';
import { TeamManagement } from './pages/TeamManagement';
import { TeamInvite } from './pages/TeamInvite';
import { TeamStats } from './pages/TeamStats';
import { Packages } from './pages/Packages';
import { PackageRequests } from './pages/PackageRequests';
import { Settings } from './pages/Settings';
import { Organizations } from './pages/Organizations';
import { PricingView } from './pages/PricingView';

// Private Route component
const PrivateRoute: React.FC<{ children: React.ReactElement }> = ({ children }) => {
  const token = localStorage.getItem('token') || localStorage.getItem('access_token');
  return token ? children : <Navigate to="/login" replace />;
};

function App() {
  return (
    <AuthProvider>
      <Router>
        <Routes>
          <Route path="/login" element={<LoginForm />} />
          <Route path="/register" element={<RegisterForm />} />
          <Route path="/forgot-password" element={<ForgotPasswordForm />} />
          <Route path="/reset-password" element={<ResetPasswordForm />} />
          
          <Route
            path="/dashboard"
            element={
              <PrivateRoute>
                <Dashboard />
              </PrivateRoute>
            }
          />
          
          <Route
            path="/super-admin/dashboard"
            element={
              <PrivateRoute>
                <SuperAdminDashboard />
              </PrivateRoute>
            }
          />
          
          <Route
            path="/super-admin/packages"
            element={
              <PrivateRoute>
                <PackageManagement />
              </PrivateRoute>
            }
          />
          
          <Route
            path="/super-admin/api-usage"
            element={
              <PrivateRoute>
                <APIUsageMonitoring />
              </PrivateRoute>
            }
          />
          
          <Route
            path="/super-admin/trials"
            element={
              <PrivateRoute>
                <TrialManagement />
              </PrivateRoute>
            }
          />
          
          <Route
            path="/super-admin/invites"
            element={
              <PrivateRoute>
                <SuperAdminInvites />
              </PrivateRoute>
            }
          />
          
          <Route
            path="/super-admin/stats"
            element={
              <PrivateRoute>
                <SystemStats />
              </PrivateRoute>
            }
          />
          
          <Route
            path="/super-admin/users"
            element={
              <PrivateRoute>
                <AllUsers />
              </PrivateRoute>
            }
          />
          
          <Route
            path="/super-admin/package-requests"
            element={
              <PrivateRoute>
                <PackageRequests />
              </PrivateRoute>
            }
          />
          
          <Route
            path="/packages"
            element={
              <PrivateRoute>
                <Packages />
              </PrivateRoute>
            }
          />
          
          <Route
            path="/leads"
            element={
              <PrivateRoute>
                <Leads />
              </PrivateRoute>
            }
          />
          
          <Route
            path="/leads/new"
            element={
              <PrivateRoute>
                <ManualLeadEntry />
              </PrivateRoute>
            }
          />
          
          <Route
            path="/leads/generate"
            element={
              <PrivateRoute>
                <LeadGeneration />
              </PrivateRoute>
            }
          />
          
          <Route
            path="/templates"
            element={
              <PrivateRoute>
                <Templates />
              </PrivateRoute>
            }
          />
          
          <Route
            path="/campaigns"
            element={
              <PrivateRoute>
                <Campaigns />
              </PrivateRoute>
            }
          />
          
          <Route
            path="/followups"
            element={
              <PrivateRoute>
                <FollowUps />
              </PrivateRoute>
            }
          />
          
          <Route
            path="/meetings"
            element={
              <PrivateRoute>
                <Meetings />
              </PrivateRoute>
            }
          />
          
          <Route
            path="/team"
            element={
              <PrivateRoute>
                <TeamManagement />
              </PrivateRoute>
            }
          />
          
          <Route
            path="/team/invite"
            element={
              <PrivateRoute>
                <TeamInvite />
              </PrivateRoute>
            }
          />
          
          <Route
            path="/team/stats"
            element={
              <PrivateRoute>
                <TeamStats />
              </PrivateRoute>
            }
          />
          
          <Route
            path="/settings"
            element={
              <PrivateRoute>
                <Settings />
              </PrivateRoute>
            }
          />
          
          <Route
            path="/organizations"
            element={
              <PrivateRoute>
                <Organizations />
              </PrivateRoute>
            }
          />
          
          <Route
            path="/pricing"
            element={
              <PrivateRoute>
                <PricingView />
              </PrivateRoute>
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

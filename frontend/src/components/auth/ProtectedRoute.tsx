import React from 'react';
import { Navigate, useLocation } from 'react-router-dom';
import { useAuth } from '../../contexts/AuthContext';

interface ProtectedRouteProps {
  children: React.ReactNode;
  requiresPackage?: boolean; // New prop to check package requirement
}

export const ProtectedRoute: React.FC<ProtectedRouteProps> = ({ 
  children, 
  requiresPackage = true // Default to true - most routes need package
}) => {
  const { user, loading } = useAuth();
  const location = useLocation();

  console.log('[ProtectedRoute] Current state:', { 
    loading, 
    hasUser: !!user, 
    path: location.pathname 
  });

  if (loading) {
    console.log('[ProtectedRoute] Still loading, showing spinner');
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading...</p>
        </div>
      </div>
    );
  }

  if (!user) {
    // Redirect to login page with return url
    console.log('[ProtectedRoute] No user found, redirecting to login');
    return <Navigate to="/login" state={{ from: location }} replace />;
  }
  
  console.log('[ProtectedRoute] User authenticated:', user.email);

  // @ts-ignore - Check if user is super admin
  const isSuperAdmin = user.is_superuser ?? false;

  // Super admins bypass all package checks
  if (isSuperAdmin) {
    return <>{children}</>;
  }

  // Check if route requires package and user doesn't have one
  if (requiresPackage) {
    // @ts-ignore - user object will have these fields from /me endpoint
    const hasApprovedPackage = user.has_approved_package ?? false;
    // @ts-ignore
    const hasPendingRequest = user.pending_package_request ?? null;
    // @ts-ignore
    const requiresSelection = user.requires_package_selection ?? true;

    // If user needs to select a package, redirect to packages page
    if (requiresSelection && location.pathname !== '/packages') {
      return <Navigate to="/packages" state={{ message: 'Please select a package to continue' }} replace />;
    }

    // If user has pending request, show waiting page
    if (hasPendingRequest && !hasApprovedPackage && location.pathname !== '/package-pending') {
      return <Navigate to="/package-pending" replace />;
    }

    // If user doesn't have approved package and not on packages/pending page, block access
    if (!hasApprovedPackage && location.pathname !== '/packages' && location.pathname !== '/package-pending') {
      return <Navigate to="/packages" state={{ message: 'Package approval required to access this feature' }} replace />;
    }
  }

  return <>{children}</>;
};

import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { DashboardLayout } from '../components/layout/DashboardLayout';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { Clock, Mail, CheckCircle, RefreshCw } from 'lucide-react';
import { useAuth } from '../contexts/AuthContext';

export const PackagePending: React.FC = () => {
  const navigate = useNavigate();
  const { user, refreshUser } = useAuth();
  const [checking, setChecking] = useState(false);

  useEffect(() => {
    // Auto-refresh every 30 seconds to check if approved
    const interval = setInterval(async () => {
      await refreshUser();
      // @ts-ignore
      if (user?.has_approved_package) {
        navigate('/dashboard');
      }
    }, 30000);

    return () => clearInterval(interval);
  }, [user, navigate, refreshUser]);

  const handleCheckStatus = async () => {
    setChecking(true);
    await refreshUser();
    setChecking(false);
    
    // @ts-ignore
    if (user?.has_approved_package) {
      navigate('/dashboard');
    }
  };

  // @ts-ignore
  const pendingRequest = user?.pending_package_request;

  return (
    <DashboardLayout>
      <div className="min-h-screen flex items-center justify-center bg-gray-50 px-4">
        <Card className="max-w-2xl w-full">
          <CardHeader className="text-center">
            <div className="mx-auto w-16 h-16 bg-yellow-100 rounded-full flex items-center justify-center mb-4">
              <Clock className="h-8 w-8 text-yellow-600" />
            </div>
            <CardTitle className="text-2xl">Package Request Pending</CardTitle>
          </CardHeader>
          <CardContent className="space-y-6">
            <div className="text-center space-y-4">
              <p className="text-gray-600">
                Your request for <span className="font-semibold text-gray-900">{pendingRequest?.package_name}</span> is currently under review.
              </p>
              
              <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                <div className="flex items-start gap-3">
                  <Mail className="h-5 w-5 text-blue-600 mt-0.5" />
                  <div className="text-left">
                    <p className="font-medium text-blue-900">What happens next?</p>
                    <ul className="mt-2 space-y-2 text-sm text-blue-800">
                      <li className="flex items-start gap-2">
                        <CheckCircle className="h-4 w-4 mt-0.5 flex-shrink-0" />
                        <span>Our Super Admin team will review your request</span>
                      </li>
                      <li className="flex items-start gap-2">
                        <CheckCircle className="h-4 w-4 mt-0.5 flex-shrink-0" />
                        <span>You'll receive an email notification once approved</span>
                      </li>
                      <li className="flex items-start gap-2">
                        <CheckCircle className="h-4 w-4 mt-0.5 flex-shrink-0" />
                        <span>After approval, you can access all AI features</span>
                      </li>
                    </ul>
                  </div>
                </div>
              </div>

              <div className="pt-4 space-y-3">
                <p className="text-sm text-gray-500">
                  Requested on: {pendingRequest?.requested_at ? new Date(pendingRequest.requested_at).toLocaleString() : 'N/A'}
                </p>
                
                <Button
                  onClick={handleCheckStatus}
                  disabled={checking}
                  className="w-full sm:w-auto"
                >
                  {checking ? (
                    <>
                      <RefreshCw className="h-4 w-4 mr-2 animate-spin" />
                      Checking...
                    </>
                  ) : (
                    <>
                      <RefreshCw className="h-4 w-4 mr-2" />
                      Check Approval Status
                    </>
                  )}
                </Button>
              </div>

              <div className="pt-6 border-t">
                <p className="text-sm text-gray-500">
                  Need help? Contact our support team at{' '}
                  <a href="mailto:support@sics.co.za" className="text-blue-600 hover:underline">
                    support@sics.co.za
                  </a>
                </p>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </DashboardLayout>
  );
};

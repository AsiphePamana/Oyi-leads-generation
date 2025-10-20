import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { DashboardLayout } from '../components/layout/DashboardLayout';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { Check, X, Zap, Crown, Rocket, Loader2, Clock, AlertCircle } from 'lucide-react';

interface PackageData {
  id: number;
  name: string;
  display_name: string;
  description: string;
  price_monthly: number;
  price_yearly: number;
  is_trial: boolean;
  trial_duration_days: number;
  allow_google_maps: boolean;
  allow_linkedin: boolean;
  allow_facebook: boolean;
  lead_generation_limit: number;
  email_sending_limit: number;
  team_members_limit: number;
  campaigns_limit: number;
  ai_email_generation: boolean;
  ai_response_analysis: boolean;
  ai_lead_scoring: boolean;
  allow_api_access: boolean;
  allow_webhooks: boolean;
  priority_support: boolean;
  is_active: boolean;
}

interface PackageRequest {
  id: number;
  package_id: number;
  status: 'pending' | 'approved' | 'rejected';
  requested_at: string;
}

export const PricingView: React.FC = () => {
  const navigate = useNavigate();
  const [packages, setPackages] = useState<PackageData[]>([]);
  const [loading, setLoading] = useState(true);
  const [requesting, setRequesting] = useState<number | null>(null);
  const [pendingRequests, setPendingRequests] = useState<PackageRequest[]>([]);
  const [billingCycle, setBillingCycle] = useState<'monthly' | 'yearly'>('monthly');

  useEffect(() => {
    fetchPackages();
    fetchPendingRequests();
  }, []);

  const fetchPackages = async () => {
    try {
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      const apiBaseUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000';
      const response = await fetch(`${apiBaseUrl}/api/v1/packages`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      
      if (response.ok) {
        const data = await response.json();
        setPackages(data.packages || []);
      }
    } catch (error) {
      console.error('Error fetching packages:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchPendingRequests = async () => {
    try {
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      const apiBaseUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000';
      const response = await fetch(`${apiBaseUrl}/api/v1/package-requests/my-requests`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      
      if (response.ok) {
        const data = await response.json();
        setPendingRequests(data.requests || []);
      }
    } catch (error) {
      console.error('Error fetching requests:', error);
    }
  };

  const handleRequestAccess = async (packageId: number) => {
    setRequesting(packageId);
    try {
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      const apiBaseUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000';
      const response = await fetch(`${apiBaseUrl}/api/v1/package-requests`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ package_id: packageId })
      });
      
      if (response.ok) {
        alert('Package access requested! A Super Admin will review your request.');
        fetchPendingRequests();
      } else {
        const error = await response.json();
        alert(error.detail || 'Failed to request package access');
      }
    } catch (error) {
      console.error('Error requesting package:', error);
      alert('Failed to request package access');
    } finally {
      setRequesting(null);
    }
  };

  const getPackageIcon = (packageName: string) => {
    if (packageName.toLowerCase().includes('trial')) return Clock;
    if (packageName.toLowerCase().includes('pro') || packageName.toLowerCase().includes('premium')) return Crown;
    if (packageName.toLowerCase().includes('enterprise')) return Rocket;
    return Zap;
  };

  const getRequestStatus = (packageId: number) => {
    return pendingRequests.find(req => req.package_id === packageId);
  };

  const formatPrice = (price: number) => {
    return new Intl.NumberFormat('en-ZA', {
      style: 'currency',
      currency: 'ZAR'
    }).format(price);
  };

  const calculateYearlySavings = (monthly: number, yearly: number) => {
    const monthlyCost = monthly * 12;
    const savings = monthlyCost - yearly;
    const percentage = (savings / monthlyCost) * 100;
    return { savings, percentage };
  };

  if (loading) {
    return (
      <DashboardLayout>
        <div className="flex items-center justify-center h-64">
          <div className="text-center">
            <Loader2 className="h-12 w-12 animate-spin text-blue-600 mx-auto mb-4" />
            <p className="text-gray-600">Loading pricing plans...</p>
          </div>
        </div>
      </DashboardLayout>
    );
  }

  return (
    <DashboardLayout>
      <div className="space-y-8">
        {/* Header */}
        <div className="text-center">
          <h1 className="text-4xl font-bold text-gray-900 mb-4">
            Choose Your Plan
          </h1>
          <p className="text-xl text-gray-600 max-w-2xl mx-auto">
            Select the perfect plan for your lead generation needs. 
            All plans include our core features with varying limits and capabilities.
          </p>
        </div>

        {/* Billing Cycle Toggle */}
        <div className="flex items-center justify-center gap-4">
          <span className={`text-sm font-medium ${billingCycle === 'monthly' ? 'text-gray-900' : 'text-gray-500'}`}>
            Monthly
          </span>
          <button
            onClick={() => setBillingCycle(billingCycle === 'monthly' ? 'yearly' : 'monthly')}
            className="relative inline-flex h-6 w-11 items-center rounded-full bg-blue-600 transition-colors focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2"
          >
            <span
              className={`inline-block h-4 w-4 transform rounded-full bg-white transition-transform ${
                billingCycle === 'yearly' ? 'translate-x-6' : 'translate-x-1'
              }`}
            />
          </button>
          <span className={`text-sm font-medium ${billingCycle === 'yearly' ? 'text-gray-900' : 'text-gray-500'}`}>
            Yearly
            <span className="ml-2 text-xs text-green-600 font-semibold">Save up to 20%</span>
          </span>
        </div>

        {/* Pricing Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8 max-w-7xl mx-auto">
          {packages.map((pkg) => {
            const Icon = getPackageIcon(pkg.name);
            const request = getRequestStatus(pkg.id);
            const price = billingCycle === 'monthly' ? pkg.price_monthly : pkg.price_yearly;
            const savings = billingCycle === 'yearly' ? calculateYearlySavings(pkg.price_monthly, pkg.price_yearly) : null;
            
            return (
              <Card 
                key={pkg.id} 
                className={`relative hover:shadow-xl transition-shadow ${
                  pkg.name.toLowerCase().includes('pro') ? 'border-2 border-blue-500' : ''
                }`}
              >
                {pkg.name.toLowerCase().includes('pro') && (
                  <div className="absolute -top-4 left-1/2 transform -translate-x-1/2">
                    <span className="bg-blue-500 text-white px-4 py-1 rounded-full text-sm font-semibold">
                      Most Popular
                    </span>
                  </div>
                )}
                
                <CardHeader className="text-center pb-8">
                  <div className="mx-auto mb-4 h-12 w-12 rounded-full bg-blue-100 flex items-center justify-center">
                    <Icon className="h-6 w-6 text-blue-600" />
                  </div>
                  <CardTitle className="text-2xl mb-2">{pkg.display_name}</CardTitle>
                  <CardDescription className="text-sm">{pkg.description}</CardDescription>
                  
                  <div className="mt-6">
                    <div className="text-4xl font-bold text-gray-900">
                      {formatPrice(price)}
                    </div>
                    <div className="text-sm text-gray-500 mt-1">
                      per {billingCycle === 'monthly' ? 'month' : 'year'}
                    </div>
                    {savings && savings.savings > 0 && (
                      <div className="text-xs text-green-600 font-semibold mt-2">
                        Save {formatPrice(savings.savings)} ({savings.percentage.toFixed(0)}%)
                      </div>
                    )}
                  </div>
                </CardHeader>

                <CardContent className="space-y-6">
                  {/* Features List */}
                  <div className="space-y-3">
                    <div className="flex items-center gap-2 text-sm">
                      <Check className="h-4 w-4 text-green-600" />
                      <span>{pkg.lead_generation_limit.toLocaleString()} leads/month</span>
                    </div>
                    <div className="flex items-center gap-2 text-sm">
                      <Check className="h-4 w-4 text-green-600" />
                      <span>{pkg.email_sending_limit.toLocaleString()} emails/month</span>
                    </div>
                    <div className="flex items-center gap-2 text-sm">
                      <Check className="h-4 w-4 text-green-600" />
                      <span>{pkg.team_members_limit} team member{pkg.team_members_limit > 1 ? 's' : ''}</span>
                    </div>
                    <div className="flex items-center gap-2 text-sm">
                      <Check className="h-4 w-4 text-green-600" />
                      <span>{pkg.campaigns_limit} campaigns</span>
                    </div>
                    
                    <div className="pt-3 border-t">
                      <p className="text-xs font-semibold text-gray-700 mb-2">Scraping Platforms:</p>
                      <div className="flex items-center gap-2 text-sm">
                        {pkg.allow_google_maps ? (
                          <Check className="h-4 w-4 text-green-600" />
                        ) : (
                          <X className="h-4 w-4 text-gray-300" />
                        )}
                        <span className={pkg.allow_google_maps ? '' : 'text-gray-400'}>Google Maps</span>
                      </div>
                      <div className="flex items-center gap-2 text-sm">
                        {pkg.allow_linkedin ? (
                          <Check className="h-4 w-4 text-green-600" />
                        ) : (
                          <X className="h-4 w-4 text-gray-300" />
                        )}
                        <span className={pkg.allow_linkedin ? '' : 'text-gray-400'}>LinkedIn</span>
                      </div>
                      <div className="flex items-center gap-2 text-sm">
                        {pkg.allow_facebook ? (
                          <Check className="h-4 w-4 text-green-600" />
                        ) : (
                          <X className="h-4 w-4 text-gray-300" />
                        )}
                        <span className={pkg.allow_facebook ? '' : 'text-gray-400'}>Facebook</span>
                      </div>
                    </div>

                    <div className="pt-3 border-t">
                      <p className="text-xs font-semibold text-gray-700 mb-2">AI Features:</p>
                      <div className="flex items-center gap-2 text-sm">
                        {pkg.ai_email_generation ? (
                          <Check className="h-4 w-4 text-green-600" />
                        ) : (
                          <X className="h-4 w-4 text-gray-300" />
                        )}
                        <span className={pkg.ai_email_generation ? '' : 'text-gray-400'}>Email Generation</span>
                      </div>
                      <div className="flex items-center gap-2 text-sm">
                        {pkg.ai_lead_scoring ? (
                          <Check className="h-4 w-4 text-green-600" />
                        ) : (
                          <X className="h-4 w-4 text-gray-300" />
                        )}
                        <span className={pkg.ai_lead_scoring ? '' : 'text-gray-400'}>Lead Scoring</span>
                      </div>
                      <div className="flex items-center gap-2 text-sm">
                        {pkg.ai_response_analysis ? (
                          <Check className="h-4 w-4 text-green-600" />
                        ) : (
                          <X className="h-4 w-4 text-gray-300" />
                        )}
                        <span className={pkg.ai_response_analysis ? '' : 'text-gray-400'}>Response Analysis</span>
                      </div>
                    </div>

                    {(pkg.allow_api_access || pkg.allow_webhooks || pkg.priority_support) && (
                      <div className="pt-3 border-t">
                        <p className="text-xs font-semibold text-gray-700 mb-2">Advanced:</p>
                        {pkg.allow_api_access && (
                          <div className="flex items-center gap-2 text-sm">
                            <Check className="h-4 w-4 text-green-600" />
                            <span>API Access</span>
                          </div>
                        )}
                        {pkg.allow_webhooks && (
                          <div className="flex items-center gap-2 text-sm">
                            <Check className="h-4 w-4 text-green-600" />
                            <span>Webhooks</span>
                          </div>
                        )}
                        {pkg.priority_support && (
                          <div className="flex items-center gap-2 text-sm">
                            <Check className="h-4 w-4 text-green-600" />
                            <span>Priority Support</span>
                          </div>
                        )}
                      </div>
                    )}
                  </div>

                  {/* Action Button */}
                  <div className="pt-4">
                    {request ? (
                      <div className="space-y-2">
                        {request.status === 'pending' && (
                          <div className="flex items-center gap-2 text-sm text-orange-600 bg-orange-50 p-3 rounded-lg">
                            <Clock className="h-4 w-4" />
                            <span className="font-medium">Request Pending Approval</span>
                          </div>
                        )}
                        {request.status === 'approved' && (
                          <div className="flex items-center gap-2 text-sm text-green-600 bg-green-50 p-3 rounded-lg">
                            <Check className="h-4 w-4" />
                            <span className="font-medium">Access Approved</span>
                          </div>
                        )}
                        {request.status === 'rejected' && (
                          <div className="flex items-center gap-2 text-sm text-red-600 bg-red-50 p-3 rounded-lg">
                            <AlertCircle className="h-4 w-4" />
                            <span className="font-medium">Request Rejected</span>
                          </div>
                        )}
                      </div>
                    ) : (
                      <Button
                        onClick={() => handleRequestAccess(pkg.id)}
                        disabled={requesting === pkg.id}
                        className="w-full"
                      >
                        {requesting === pkg.id ? (
                          <>
                            <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                            Requesting...
                          </>
                        ) : (
                          'Request Access'
                        )}
                      </Button>
                    )}
                  </div>
                </CardContent>
              </Card>
            );
          })}
        </div>

        {/* FAQ or Additional Info */}
        <div className="max-w-3xl mx-auto text-center pt-12">
          <h3 className="text-2xl font-bold text-gray-900 mb-4">
            Need Help Choosing?
          </h3>
          <p className="text-gray-600 mb-6">
            All plans require Super Admin approval before activation. 
            Once you request access, a Super Admin will review and approve your request.
          </p>
          <Button variant="outline" onClick={() => navigate('/support')}>
            Contact Support
          </Button>
        </div>
      </div>
    </DashboardLayout>
  );
};

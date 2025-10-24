import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { DashboardLayout } from '../components/layout/DashboardLayout';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { Check, Zap, Crown, Rocket, Loader2, Clock } from 'lucide-react';
import { ContactSalesForm } from '../components/forms/ContactSalesForm';

interface PackageData {
  id: number;
  name: string;
  display_name: string;
  description: string;
  price_monthly: number;
  price_yearly: number;
  is_trial: boolean;
  trial_duration_days: number;
  scraping_platforms: {
    google_maps: boolean;
    linkedin: boolean;
    facebook: boolean;
  };
  quotas: {
    lead_generation_limit: number;
    email_sending_limit: number;
    team_members_limit: number;
    campaigns_limit: number;
  };
  ai_features: {
    email_generation: boolean;
    response_analysis: boolean;
    lead_scoring: boolean;
  };
  advanced_features: {
    api_access: boolean;
    webhooks: boolean;
    custom_integrations: boolean;
    priority_support: boolean;
    dedicated_account_manager: boolean;
    white_label_options: boolean;
  };
  is_active: boolean;
}

interface PackageRequest {
  id: number;
  user_id: number;
  package_id: number;
  status: 'pending' | 'approved' | 'rejected';
  requested_at: string;
  reviewed_at?: string;
  reviewed_by?: number;
}

export const Packages: React.FC = () => {
  const navigate = useNavigate();
  const [packages, setPackages] = useState<PackageData[]>([]);
  const [loading, setLoading] = useState(true);
  const [requesting, setRequesting] = useState<number | null>(null);
  const [pendingRequests, setPendingRequests] = useState<PackageRequest[]>([]);
  const [billingCycle, setBillingCycle] = useState<'monthly' | 'yearly'>('monthly');
  const [showContactSales, setShowContactSales] = useState(false);
  const [contactSalesPackage, setContactSalesPackage] = useState('');

  useEffect(() => {
    fetchPackages();
    fetchPendingRequests();
  }, []);

  const fetchPackages = async () => {
    try {
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      const response = await fetch('http://localhost:8000/api/v1/packages', {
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
      const response = await fetch('http://localhost:8000/api/v1/package-requests/my-requests', {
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

  const handleRequestPackage = async (packageId: number) => {
    setRequesting(packageId);
    try {
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      const response = await fetch('http://localhost:8000/api/v1/package-requests', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ package_id: packageId })
      });

      if (response.ok) {
        alert('Package request submitted! Waiting for Super Admin approval.');
        fetchPendingRequests();
      } else {
        const error = await response.json();
        alert(error.detail || 'Failed to request package');
      }
    } catch (error) {
      console.error('Error requesting package:', error);
      alert('Error requesting package');
    } finally {
      setRequesting(null);
    }
  };

  const getPackageIcon = (packageName: string) => {
    if (packageName.toLowerCase().includes('trial')) return Zap;
    if (packageName.toLowerCase().includes('pro')) return Crown;
    if (packageName.toLowerCase().includes('enterprise')) return Rocket;
    return Zap;
  };

  const isPending = (packageId: number) => {
    return pendingRequests.some(req => req.package_id === packageId && req.status === 'pending');
  };

  const getRequestStatus = (packageId: number) => {
    return pendingRequests.find(req => req.package_id === packageId);
  };

  if (loading) {
    return (
      <DashboardLayout>
        <div className="flex items-center justify-center min-h-screen">
          <Loader2 className="h-8 w-8 animate-spin text-blue-600" />
        </div>
      </DashboardLayout>
    );
  }

  return (
    <DashboardLayout>
      <div className="space-y-6">
        {/* Header */}
        <div className="text-center">
          <h1 className="text-4xl font-bold text-gray-900 mb-2">Choose Your Plan</h1>
          <p className="text-lg text-gray-600">
            Select the perfect package for your lead generation needs
          </p>
          
          {/* Important Notice for New Users */}
          <div className="mt-6 max-w-3xl mx-auto">
            <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
              <div className="flex items-start gap-3">
                <Zap className="h-5 w-5 text-blue-600 mt-0.5 flex-shrink-0" />
                <div className="text-left">
                  <p className="font-medium text-blue-900">🎯 Get Started with AI-Powered Lead Generation</p>
                  <p className="mt-1 text-sm text-blue-800">
                    Select a package below to unlock AI features. After requesting, our team will review and approve your access. 
                    You'll receive an email notification once approved!
                  </p>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Billing Cycle Toggle */}
        <div className="flex justify-center">
          <div className="inline-flex rounded-lg border border-gray-200 p-1 bg-gray-50">
            <button
              onClick={() => setBillingCycle('monthly')}
              className={`px-6 py-2 rounded-md text-sm font-medium transition-colors ${
                billingCycle === 'monthly'
                  ? 'bg-white text-gray-900 shadow-sm'
                  : 'text-gray-600 hover:text-gray-900'
              }`}
            >
              Monthly
            </button>
            <button
              onClick={() => setBillingCycle('yearly')}
              className={`px-6 py-2 rounded-md text-sm font-medium transition-colors ${
                billingCycle === 'yearly'
                  ? 'bg-white text-gray-900 shadow-sm'
                  : 'text-gray-600 hover:text-gray-900'
              }`}
            >
              Yearly
              <span className="ml-2 text-xs text-green-600 font-semibold">Save 20%</span>
            </button>
          </div>
        </div>

        {/* Packages Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 max-w-7xl mx-auto">
          {packages.filter(pkg => pkg.is_active).map((pkg) => {
            const Icon = getPackageIcon(pkg.name);
            const price = billingCycle === 'monthly' ? pkg.price_monthly : pkg.price_yearly;
            const request = getRequestStatus(pkg.id);
            const isRequesting = requesting === pkg.id;
            const hasPendingRequest = isPending(pkg.id);

            return (
              <Card
                key={pkg.id}
                className={`relative hover:shadow-xl transition-shadow ${
                  pkg.name.toLowerCase().includes('pro')
                    ? 'border-2 border-blue-500 shadow-lg'
                    : ''
                }`}
              >
                {pkg.name.toLowerCase().includes('pro') && (
                  <div className="absolute -top-4 left-1/2 transform -translate-x-1/2">
                    <span className="bg-gradient-to-r from-blue-600 to-purple-600 text-white px-4 py-1 rounded-full text-sm font-semibold">
                      Most Popular
                    </span>
                  </div>
                )}

                <CardHeader>
                  <div className="flex items-center justify-between mb-4">
                    <div className="bg-gradient-to-br from-blue-500 to-purple-600 p-3 rounded-lg">
                      <Icon className="h-6 w-6 text-white" />
                    </div>
                    {pkg.is_trial && (
                      <span className="text-xs font-semibold text-green-600 bg-green-50 px-2 py-1 rounded">
                        {pkg.trial_duration_days} Days Free
                      </span>
                    )}
                  </div>
                  <CardTitle className="text-2xl">{pkg.display_name}</CardTitle>
                  <CardDescription className="mt-2">{pkg.description}</CardDescription>
                  
                  <div className="mt-4">
                    {pkg.name.toLowerCase().includes('enterprise') ? (
                      <div>
                        <div className="text-2xl font-bold text-gray-900">Custom Pricing</div>
                        <p className="text-sm text-gray-600 mt-1">Contact sales for pricing</p>
                      </div>
                    ) : (
                      <>
                        <div className="flex items-baseline">
                          <span className="text-4xl font-bold text-gray-900">
                            ${price}
                          </span>
                          <span className="text-gray-600 ml-2">
                            /{billingCycle === 'monthly' ? 'month' : 'year'}
                          </span>
                        </div>
                        {billingCycle === 'yearly' && (
                          <p className="text-sm text-green-600 mt-1">
                            Save ${(pkg.price_monthly * 12 - pkg.price_yearly).toFixed(2)} per year
                          </p>
                        )}
                      </>
                    )}
                  </div>
                </CardHeader>

                <CardContent>
                  <div className="space-y-4">
                    {/* Features List */}
                    <div className="space-y-3">
                      <h4 className="font-semibold text-gray-900">Features:</h4>
                      
                      {/* Scraping Platforms */}
                      {pkg.scraping_platforms.google_maps && (
                        <div className="flex items-start gap-2">
                          <Check className="h-5 w-5 text-green-600 flex-shrink-0 mt-0.5" />
                          <span className="text-sm text-gray-700">Google Maps Scraping</span>
                        </div>
                      )}
                      {pkg.scraping_platforms.linkedin && (
                        <div className="flex items-start gap-2">
                          <Check className="h-5 w-5 text-green-600 flex-shrink-0 mt-0.5" />
                          <span className="text-sm text-gray-700">LinkedIn Scraping</span>
                        </div>
                      )}
                      {pkg.scraping_platforms.facebook && (
                        <div className="flex items-start gap-2">
                          <Check className="h-5 w-5 text-green-600 flex-shrink-0 mt-0.5" />
                          <span className="text-sm text-gray-700">Facebook Scraping</span>
                        </div>
                      )}

                      {/* Quotas */}
                      <div className="flex items-start gap-2">
                        <Check className="h-5 w-5 text-green-600 flex-shrink-0 mt-0.5" />
                        <span className="text-sm text-gray-700">
                          {pkg.quotas.lead_generation_limit.toLocaleString()} Leads/month
                        </span>
                      </div>
                      <div className="flex items-start gap-2">
                        <Check className="h-5 w-5 text-green-600 flex-shrink-0 mt-0.5" />
                        <span className="text-sm text-gray-700">
                          {pkg.quotas.email_sending_limit.toLocaleString()} Emails/month
                        </span>
                      </div>
                      <div className="flex items-start gap-2">
                        <Check className="h-5 w-5 text-green-600 flex-shrink-0 mt-0.5" />
                        <span className="text-sm text-gray-700">
                          {pkg.quotas.team_members_limit} Team Members
                        </span>
                      </div>
                      <div className="flex items-start gap-2">
                        <Check className="h-5 w-5 text-green-600 flex-shrink-0 mt-0.5" />
                        <span className="text-sm text-gray-700">
                          {pkg.quotas.campaigns_limit} Campaigns
                        </span>
                      </div>

                      {/* AI Features */}
                      {pkg.ai_features.email_generation && (
                        <div className="flex items-start gap-2">
                          <Check className="h-5 w-5 text-green-600 flex-shrink-0 mt-0.5" />
                          <span className="text-sm text-gray-700">AI Email Generation</span>
                        </div>
                      )}
                      {pkg.ai_features.response_analysis && (
                        <div className="flex items-start gap-2">
                          <Check className="h-5 w-5 text-green-600 flex-shrink-0 mt-0.5" />
                          <span className="text-sm text-gray-700">AI Response Analysis</span>
                        </div>
                      )}
                      {pkg.ai_features.lead_scoring && (
                        <div className="flex items-start gap-2">
                          <Check className="h-5 w-5 text-green-600 flex-shrink-0 mt-0.5" />
                          <span className="text-sm text-gray-700">AI Lead Scoring</span>
                        </div>
                      )}

                      {/* Advanced Features */}
                      {pkg.advanced_features?.priority_support && (
                        <div className="flex items-start gap-2">
                          <Check className="h-5 w-5 text-green-600 flex-shrink-0 mt-0.5" />
                          <span className="text-sm text-gray-700">Priority Support</span>
                        </div>
                      )}
                      {pkg.advanced_features?.api_access && (
                        <div className="flex items-start gap-2">
                          <Check className="h-5 w-5 text-green-600 flex-shrink-0 mt-0.5" />
                          <span className="text-sm text-gray-700">API Access</span>
                        </div>
                      )}
                      {pkg.advanced_features?.webhooks && (
                        <div className="flex items-start gap-2">
                          <Check className="h-5 w-5 text-green-600 flex-shrink-0 mt-0.5" />
                          <span className="text-sm text-gray-700">Webhooks</span>
                        </div>
                      )}
                      {pkg.advanced_features?.custom_integrations && (
                        <div className="flex items-start gap-2">
                          <Check className="h-5 w-5 text-green-600 flex-shrink-0 mt-0.5" />
                          <span className="text-sm text-gray-700">Custom Integrations</span>
                        </div>
                      )}
                      {pkg.advanced_features?.dedicated_account_manager && (
                        <div className="flex items-start gap-2">
                          <Check className="h-5 w-5 text-green-600 flex-shrink-0 mt-0.5" />
                          <span className="text-sm text-gray-700">Dedicated Account Manager</span>
                        </div>
                      )}
                      {pkg.advanced_features?.white_label_options && (
                        <div className="flex items-start gap-2">
                          <Check className="h-5 w-5 text-green-600 flex-shrink-0 mt-0.5" />
                          <span className="text-sm text-gray-700">White-label Options</span>
                        </div>
                      )}
                    </div>

                    {/* Action Button */}
                    <div className="pt-4">
                      {request?.status === 'pending' ? (
                        <Button
                          className="w-full"
                          variant="outline"
                          disabled
                        >
                          <Clock className="h-4 w-4 mr-2" />
                          Pending Approval
                        </Button>
                      ) : request?.status === 'approved' ? (
                        <Button
                          className="w-full bg-green-600 hover:bg-green-700"
                          disabled
                        >
                          <Check className="h-4 w-4 mr-2" />
                          Approved
                        </Button>
                      ) : pkg.name.toLowerCase().includes('enterprise') ? (
                        <Button
                          className="w-full bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700"
                          onClick={() => {
                            setContactSalesPackage(pkg.display_name);
                            setShowContactSales(true);
                          }}
                        >
                          Contact Sales
                        </Button>
                      ) : (
                        <Button
                          className="w-full bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700"
                          onClick={() => handleRequestPackage(pkg.id)}
                          disabled={isRequesting}
                        >
                          {isRequesting ? (
                            <>
                              <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                              Requesting...
                            </>
                          ) : (
                            <>
                              Request Package
                            </>
                          )}
                        </Button>
                      )}
                    </div>
                  </div>
                </CardContent>
              </Card>
            );
          })}
        </div>

        {/* Help Section */}
        <div className="text-center mt-12">
          <p className="text-gray-600">
            Need help choosing? {' '}
            <button
              onClick={() => {
                setContactSalesPackage('Enterprise');
                setShowContactSales(true);
              }}
              className="text-blue-600 hover:underline font-medium"
            >
              Contact our sales team
            </button>
          </p>
        </div>
      </div>

      {/* Contact Sales Modal */}
      <ContactSalesForm
        isOpen={showContactSales}
        onClose={() => setShowContactSales(false)}
        packageName={contactSalesPackage}
      />
    </DashboardLayout>
  );
};

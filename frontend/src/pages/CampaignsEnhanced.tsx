import React, { useEffect, useState, useCallback } from 'react';
import { useLocation } from 'react-router-dom';
import { DashboardLayout } from '../components/layout/DashboardLayout';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { CampaignWizard } from '../components/CampaignWizard';
import { CampaignAnalytics } from '../components/CampaignAnalytics';
import { CampaignProgress, CompactCampaignProgress } from '../components/CampaignProgress';
import { CampaignStatusBadge } from '../components/ui/CampaignStatus';
import { campaignApi, Campaign } from '../services/campaignApi';
import { 
  Send, 
  Plus, 
  Eye, 
  Edit, 
  Trash2, 
  Pause, 
  Play, 
  Mail, 
  Users, 
  TrendingUp,
  Clock,
  CheckCircle,
  BarChart3,
  XCircle,
  AlertCircle,
  RefreshCw
} from 'lucide-react';

interface QuotaInfo {
  has_package: boolean;
  package: any;
  quotas: {
    campaigns: { current: number; limit: number; remaining: number; exceeded: boolean };
    leads: { current: number; limit: number; remaining: number; exceeded: boolean };
    emails: { current: number; limit: number; remaining: number; exceeded: boolean };
    team_members: { current: number; limit: number; remaining: number; exceeded: boolean };
  };
  features: any;
}

interface CampaignProgress {
  [campaignId: number]: {
    sent: number;
    total: number;
    percentage: number;
  };
}

export const CampaignsEnhanced: React.FC = () => {
  const location = useLocation();
  const [campaigns, setCampaigns] = useState<Campaign[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [showCreateWizard, setShowCreateWizard] = useState(false);
  const [organizationId, setOrganizationId] = useState<number | null>(null);
  const [creatingOrg, setCreatingOrg] = useState(false);
  const [analyticsOpen, setAnalyticsOpen] = useState(false);
  const [selectedCampaignId, setSelectedCampaignId] = useState<number | null>(null);
  const [preSelectedLeads, setPreSelectedLeads] = useState<number[]>([]);
  const [quotaInfo, setQuotaInfo] = useState<QuotaInfo | null>(null);
  const [showQuotaWarning, setShowQuotaWarning] = useState(false);
  const [lastUpdated, setLastUpdated] = useState<Date>(new Date());
  const [isPolling, setIsPolling] = useState(false);
  
  // Real-time progress tracking
  const [campaignProgress, setCampaignProgress] = useState<CampaignProgress>({});

  // Simple notification helpers (no WebSocket)
  const showSuccess = (message: string) => {
    console.log('[Success]', message);
    // You can add toast notifications here if you have a toast library
  };
  
  const showError = (message: string) => {
    console.error('[Error]', message);
    // You can add toast notifications here if you have a toast library
  };

  // Fetch organization ID
  useEffect(() => {
    const fetchOrganization = async () => {
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      if (!token) {
        setLoading(false);
        setError('Please log in to view campaigns');
        return;
      }

      try {
        const response = await fetch('http://localhost:8000/api/v1/organizations/', {
          headers: { 'Authorization': `Bearer ${token}` }
        });
        
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        
        const orgs = await response.json();
        if (orgs && orgs.length > 0) {
          setOrganizationId(orgs[0].id);
          setError(null);
        } else {
          setError('No organization found. Please create an organization first.');
          setLoading(false);
        }
      } catch (err: any) {
        console.error('Error fetching organization:', err);
        setError('Failed to load organization');
        setLoading(false);
      }
    };
    fetchOrganization();
  }, []);

  // Fetch campaigns
  const fetchCampaigns = useCallback(async (silent = false) => {
    if (!organizationId) return;

    try {
      if (!silent) setLoading(true);
      setIsPolling(true);
      const response = await campaignApi.getCampaigns({ organization_id: organizationId });
      setCampaigns(response.data.campaigns || []);
      setLastUpdated(new Date());
      setError(null);
    } catch (err: any) {
      console.error('Error fetching campaigns:', err);
      if (!silent) {
        setError('Failed to load campaigns');
        showError('Failed to load campaigns');
      }
    } finally {
      if (!silent) setLoading(false);
      setIsPolling(false);
    }
  }, [organizationId]);

  useEffect(() => {
    if (organizationId) {
      fetchCampaigns();
    }
  }, [organizationId, fetchCampaigns]);

  // Handle navigation from Leads page with preselected leads
  useEffect(() => {
    const state = location.state as any;
    if (state?.selectedLeads && state.selectedLeads.length > 0) {
      setPreSelectedLeads(state.selectedLeads);
      if (state.openWizard) {
        setShowCreateWizard(true);
      }
      // Clear the state after using it
      window.history.replaceState({}, document.title);
    }
  }, [location]);

  // Polling logic - Smart intervals based on campaign status
  useEffect(() => {
    if (!organizationId) return;
    
    // Determine polling interval based on campaign states
    const hasRunningCampaigns = campaigns.some(c => c.status === 'running');
    const pollInterval = hasRunningCampaigns ? 10000 : 30000; // 10s if active, 30s if idle
    
    const intervalId = setInterval(() => {
      fetchCampaigns(true); // Silent polling - no loading spinner
    }, pollInterval);
    
    // Stop polling when tab is not visible
    const handleVisibilityChange = () => {
      if (document.hidden) {
        clearInterval(intervalId);
      }
    };
    
    document.addEventListener('visibilitychange', handleVisibilityChange);
    
    return () => {
      clearInterval(intervalId);
      document.removeEventListener('visibilitychange', handleVisibilityChange);
    };
  }, [organizationId, campaigns, fetchCampaigns]);

  // Fetch quota info
  useEffect(() => {
    const fetchQuota = async () => {
      if (!organizationId) return;
      try {
        const quota = await campaignApi.getQuotaInfo(organizationId);
        setQuotaInfo(quota);
      } catch (err) {
        console.error('Error fetching quota:', err);
      }
    };
    fetchQuota();
  }, [organizationId]);

  const handleSendCampaign = async (campaignId: number) => {
    try {
      await campaignApi.startCampaign(campaignId);
      showSuccess('Campaign started! Watch for real-time updates.');
      fetchCampaigns();
    } catch (err: any) {
      showError(err.message || 'Failed to start campaign');
    }
  };

  const handlePauseCampaign = async (campaignId: number) => {
    try {
      await campaignApi.pauseCampaign(campaignId);
      showSuccess('Campaign paused');
      fetchCampaigns();
    } catch (err: any) {
      showError(err.message || 'Failed to pause campaign');
    }
  };

  const handleResumeCampaign = async (campaignId: number) => {
    try {
      await campaignApi.resumeCampaign(campaignId);
      showSuccess('Campaign resumed');
      fetchCampaigns();
    } catch (err: any) {
      showError(err.message || 'Failed to resume campaign');
    }
  };

  const handleDeleteCampaign = async (campaignId: number) => {
    if (!window.confirm('Are you sure you want to delete this campaign? This action cannot be undone.')) {
      return;
    }
    try {
      await campaignApi.deleteCampaign(campaignId);
      showSuccess('Campaign deleted successfully');
      fetchCampaigns();
    } catch (err: any) {
      showError(err.message || 'Failed to delete campaign');
    }
  };

  const handleCreateCampaign = async (campaignData: any) => {
    if (!organizationId) {
      showError('Organization ID is required');
      return;
    }

    try {
      const payload = {
        name: campaignData.name,
        subject: campaignData.subject,
        body: campaignData.body,
        organization_id: organizationId,
        target_lead_ids: JSON.stringify(campaignData.selectedLeads),
        email_template_id: campaignData.templateId,
        send_immediately: campaignData.sendImmediately || false,
        scheduled_at: campaignData.scheduledAt,
      };

      const response = await campaignApi.createCampaign(payload);
      showSuccess('Campaign created successfully!');
      
      // If send immediately, start the campaign
      if (campaignData.sendImmediately && response.data.id) {
        try {
          await campaignApi.startCampaign(response.data.id);
          showSuccess('Campaign started!');
        } catch (err: any) {
          showError('Campaign created but failed to start: ' + (err.message || 'Unknown error'));
        }
      }
      
      setShowCreateWizard(false);
      setPreSelectedLeads([]);
      fetchCampaigns();
    } catch (err: any) {
      showError(err.message || 'Failed to create campaign');
    }
  };

  const calculateOpenRate = (campaign: Campaign): string => {
    if (!campaign.emails_sent || campaign.emails_sent === 0) return '0.0';
    return ((campaign.emails_opened || 0) / campaign.emails_sent * 100).toFixed(1);
  };

  const calculateClickRate = (campaign: Campaign): string => {
    if (!campaign.emails_opened || campaign.emails_opened === 0) return '0.0';
    return ((campaign.emails_clicked || 0) / campaign.emails_opened * 100).toFixed(1);
  };

  return (
    <DashboardLayout>
      <div className="space-y-6">
        {/* Header with Auto-Refresh Status */}
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">Email Campaigns</h1>
            <p className="text-gray-600 mt-1">Create and manage your email marketing campaigns</p>
          </div>
          <div className="flex items-center gap-3">
            {/* Last Updated Indicator */}
            <div className="flex items-center gap-2 px-3 py-1.5 rounded-full text-sm bg-blue-50 text-blue-700">
              <RefreshCw className={`h-4 w-4 ${isPolling ? 'animate-spin' : ''}`} />
              <span className="text-xs">
                Updated {Math.floor((Date.now() - lastUpdated.getTime()) / 1000)}s ago
              </span>
            </div>
            <Button 
              onClick={() => fetchCampaigns()} 
              variant="outline"
              size="sm"
              disabled={isPolling}
            >
              <RefreshCw className={`h-4 w-4 mr-2 ${isPolling ? 'animate-spin' : ''}`} />
              Refresh
            </Button>
            <Button onClick={() => setShowCreateWizard(true)}>
              <Plus className="h-4 w-4 mr-2" />
              Create Campaign
            </Button>
          </div>
        </div>

        {/* Quota Warning */}
        {quotaInfo?.quotas?.campaigns?.exceeded && (
          <Card className="border-orange-200 bg-orange-50">
            <CardContent className="pt-4">
              <div className="flex items-start gap-3">
                <AlertCircle className="h-5 w-5 text-orange-600" />
                <div>
                  <h4 className="font-semibold text-orange-900">Campaign Limit Reached</h4>
                  <p className="text-sm text-orange-700 mt-1">
                    You've reached your campaign limit ({quotaInfo.quotas.campaigns.current}/{quotaInfo.quotas.campaigns.limit}). 
                    Upgrade your plan to create more campaigns.
                  </p>
                  <Button 
                    variant="outline"
                    size="sm"
                    className="mt-3"
                    onClick={() => window.location.href = '/packages'}
                  >
                    View Upgrade Options
                  </Button>
                </div>
              </div>
            </CardContent>
          </Card>
        )}

        {/* Error State */}
        {error && (
          <Card className="border-red-200 bg-red-50">
            <CardContent className="pt-4">
              <div className="flex items-center gap-2 text-red-700">
                <AlertCircle className="h-5 w-5" />
                <p>{error}</p>
              </div>
            </CardContent>
          </Card>
        )}

        {/* Loading State */}
        {loading && !campaigns.length && (
          <Card>
            <CardContent className="pt-6">
              <div className="text-center py-12">
                <div className="animate-spin h-8 w-8 border-4 border-blue-600 border-t-transparent rounded-full mx-auto"></div>
                <p className="text-gray-600 mt-4">Loading campaigns...</p>
              </div>
            </CardContent>
          </Card>
        )}

        {/* Campaign Stats Summary */}
        {!loading && campaigns.length > 0 && (
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <Card>
              <CardContent className="pt-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm text-gray-600">Total Campaigns</p>
                    <p className="text-2xl font-bold text-gray-900">{campaigns.length}</p>
                  </div>
                  <Send className="h-8 w-8 text-blue-600" />
                </div>
              </CardContent>
            </Card>
            
            <Card>
              <CardContent className="pt-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm text-gray-600">Active</p>
                    <p className="text-2xl font-bold text-green-600">
                      {campaigns.filter(c => c.status === 'running' || c.status === 'sending').length}
                    </p>
                  </div>
                  <Play className="h-8 w-8 text-green-600" />
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardContent className="pt-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm text-gray-600">Completed</p>
                    <p className="text-2xl font-bold text-purple-600">
                      {campaigns.filter(c => c.status === 'completed').length}
                    </p>
                  </div>
                  <CheckCircle className="h-8 w-8 text-purple-600" />
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardContent className="pt-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm text-gray-600">Total Sent</p>
                    <p className="text-2xl font-bold text-gray-900">
                      {campaigns.reduce((sum, c) => sum + (c.emails_sent || 0), 0)}
                    </p>
                  </div>
                  <Mail className="h-8 w-8 text-blue-600" />
                </div>
              </CardContent>
            </Card>
          </div>
        )}

        {/* Campaign List */}
        {!loading && campaigns.length === 0 ? (
          <Card>
            <CardContent className="py-12 text-center">
              <Send className="h-12 w-12 text-gray-400 mx-auto mb-4" />
              <h3 className="text-lg font-semibold text-gray-900 mb-2">No campaigns yet</h3>
              <p className="text-gray-600 mb-4">
                Get started by creating your first email campaign
              </p>
              <Button onClick={() => setShowCreateWizard(true)}>
                <Plus className="h-4 w-4 mr-2" />
                Create Your First Campaign
              </Button>
            </CardContent>
          </Card>
        ) : (
          <div className="space-y-4">
            {campaigns.map(campaign => {
              const isActive = campaign.status === 'running' || campaign.status === 'sending';
              const progress = campaignProgress[campaign.id];

              return (
                <Card key={campaign.id} className="hover:shadow-lg transition-shadow">
                  <CardContent className="pt-6">
                    <div className="space-y-4">
                      {/* Header */}
                      <div className="flex items-start justify-between">
                        <div className="flex-1">
                          <div className="flex items-center gap-3 mb-2">
                            <h3 className="text-lg font-semibold text-gray-900">{campaign.name}</h3>
                            <CampaignStatusBadge 
                              status={campaign.status as any} 
                              animated={isActive}
                            />
                          </div>
                          <p className="text-sm text-gray-600">
                            <strong>Subject:</strong> {campaign.subject}
                          </p>
                        </div>

                        {/* Actions */}
                        <div className="flex items-center gap-2 ml-4">
                          <Button 
                            variant="outline" 
                            size="sm"
                            title="View details"
                            onClick={() => {
                              setSelectedCampaignId(campaign.id);
                              setAnalyticsOpen(true);
                            }}
                          >
                            <Eye className="h-4 w-4" />
                          </Button>
                          <Button 
                            variant="outline" 
                            size="sm"
                            title="View analytics"
                            onClick={() => {
                              setSelectedCampaignId(campaign.id);
                              setAnalyticsOpen(true);
                            }}
                          >
                            <BarChart3 className="h-4 w-4" />
                          </Button>
                          {campaign.status === 'draft' && (
                            <>
                              <Button 
                                variant="outline" 
                                size="sm"
                                title="Edit campaign"
                              >
                                <Edit className="h-4 w-4" />
                              </Button>
                              <Button 
                                variant="outline" 
                                size="sm"
                                title="Delete campaign"
                                onClick={() => handleDeleteCampaign(campaign.id)}
                                className="text-red-600 hover:text-red-700 hover:bg-red-50"
                              >
                                <Trash2 className="h-4 w-4" />
                              </Button>
                              <Button 
                                variant="default" 
                                size="sm"
                                onClick={() => handleSendCampaign(campaign.id)}
                              >
                                <Send className="h-4 w-4 mr-1" />
                                Send
                              </Button>
                            </>
                          )}
                          {(campaign.status === 'completed' || campaign.status === 'cancelled') && (
                            <Button 
                              variant="outline" 
                              size="sm"
                              title="Delete campaign"
                              onClick={() => handleDeleteCampaign(campaign.id)}
                              className="text-red-600 hover:text-red-700 hover:bg-red-50"
                            >
                              <Trash2 className="h-4 w-4" />
                            </Button>
                          )}
                          {(campaign.status === 'sending' || campaign.status === 'running') && (
                            <Button 
                              variant="outline" 
                              size="sm"
                              onClick={() => handlePauseCampaign(campaign.id)}
                            >
                              <Pause className="h-4 w-4" />
                            </Button>
                          )}
                          {campaign.status === 'paused' && (
                            <Button 
                              variant="default" 
                              size="sm"
                              onClick={() => handleResumeCampaign(campaign.id)}
                            >
                              <Play className="h-4 w-4" />
                            </Button>
                          )}
                        </div>
                      </div>

                      {/* Progress Bar for Active Campaigns */}
                      {isActive && (
                        <CompactCampaignProgress
                          emailsSent={campaign.emails_sent || 0}
                          totalRecipients={campaign.total_recipients || 0}
                          status={campaign.status}
                          realTimeUpdate={progress}
                        />
                      )}

                      {/* Stats Grid */}
                      <div className="grid grid-cols-2 md:grid-cols-5 gap-4 pt-2">
                        <div>
                          <p className="text-xs text-gray-500">Recipients</p>
                          <p className="text-lg font-semibold text-gray-900">{campaign.total_recipients}</p>
                        </div>
                        <div>
                          <p className="text-xs text-gray-500">Sent</p>
                          <p className="text-lg font-semibold text-gray-900">
                            {progress?.sent ?? campaign.emails_sent ?? 0}
                          </p>
                        </div>
                        <div>
                          <p className="text-xs text-gray-500">Opened</p>
                          <p className="text-lg font-semibold text-green-600">
                            {campaign.emails_opened || 0} ({calculateOpenRate(campaign)}%)
                          </p>
                        </div>
                        <div>
                          <p className="text-xs text-gray-500">Clicked</p>
                          <p className="text-lg font-semibold text-blue-600">
                            {campaign.emails_clicked || 0} ({calculateClickRate(campaign)}%)
                          </p>
                        </div>
                        <div>
                          <p className="text-xs text-gray-500">
                            {campaign.scheduled_at ? 'Scheduled' : 'Created'}
                          </p>
                          <p className="text-sm text-gray-900">
                            {new Date(campaign.scheduled_at || campaign.created_at).toLocaleDateString()}
                          </p>
                        </div>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              );
            })}
          </div>
        )}

        {/* Campaign Wizard Modal */}
        {showCreateWizard && organizationId && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4 overflow-y-auto">
            <div className="bg-white rounded-lg max-w-4xl w-full max-h-[90vh] overflow-y-auto">
              <CampaignWizard
                isOpen={showCreateWizard}
                organizationId={organizationId}
                preSelectedLeads={preSelectedLeads}
                onClose={() => {
                  setShowCreateWizard(false);
                  setPreSelectedLeads([]);
                }}
                onSave={handleCreateCampaign}
              />
            </div>
          </div>
        )}

        {/* Analytics Modal */}
        {analyticsOpen && selectedCampaignId && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
            <div className="bg-white rounded-lg max-w-6xl w-full max-h-[90vh] overflow-y-auto p-6">
              <div className="flex items-center justify-between mb-4">
                <h2 className="text-2xl font-bold">Campaign Analytics</h2>
                <Button variant="outline" onClick={() => setAnalyticsOpen(false)}>
                  Close
                </Button>
              </div>
              <CampaignAnalytics 
                campaignId={selectedCampaignId} 
                organizationId={organizationId || 0}
              />
            </div>
          </div>
        )}
      </div>
    </DashboardLayout>
  );
};

export default CampaignsEnhanced;

import React, { useEffect, useState } from 'react';
import { useLocation } from 'react-router-dom';
import { DashboardLayout } from '../components/layout/DashboardLayout';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { CampaignWizard } from '../components/CampaignWizard';
import { CampaignAnalytics } from '../components/CampaignAnalytics';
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
  AlertCircle
} from 'lucide-react';

interface QuotaInfo {
  campaigns: { current: number; limit: number; exceeded: boolean };
}

export const Campaigns: React.FC = () => {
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

  // Fetch organization ID first
  useEffect(() => {
    const fetchOrganization = async () => {
      // Check if user is authenticated
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      if (!token) {
        console.log('No token found, skipping organization fetch');
        setLoading(false);
        setError('Please log in to view campaigns');
        return;
      }

      try {
        const apiBaseUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000';
        const response = await fetch(`${apiBaseUrl}/api/v1/organizations/`, {
          headers: { 'Authorization': `Bearer ${token}` }
        });
        
        if (!response.ok) {
          throw new Error(`HTTP ${response.status}`);
        }
        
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

  const handleCreateOrganization = async () => {
    console.log('handleCreateOrganization called');
    const orgName = prompt('Enter your organization name:', 'My Organization');
    if (!orgName) {
      console.log('No organization name entered');
      return;
    }

    console.log('Creating organization:', orgName);
    setCreatingOrg(true);
    try {
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      console.log('Calling organizations API...');
      const response = await fetch('http://localhost:8000/api/v1/organizations/', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ name: orgName })
      });
      
      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to create organization');
      }
      
      const data = await response.json();
      console.log('Organization created:', data);
      setOrganizationId(data.id);
      setError(null);
      alert(`Organization "${orgName}" created successfully!`);
      // Refresh the page to load campaigns
      window.location.reload();
    } catch (err: any) {
      console.error('Error creating organization:', err);
      alert(err.message || 'Failed to create organization');
    } finally {
      setCreatingOrg(false);
    }
  };

  // Handle navigation from Leads page
  useEffect(() => {
    const state = location.state as { selectedLeads?: number[]; openWizard?: boolean } | null;
    if (state?.selectedLeads && state?.openWizard) {
      setPreSelectedLeads(state.selectedLeads);
      setShowCreateWizard(true);
      // Clear the location state to prevent reopening on refresh
      window.history.replaceState({}, document.title);
    }
  }, [location]);

  // Fetch campaigns from API
  const fetchQuotas = async () => {
    if (!organizationId) return;
    
    try {
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      const response = await fetch(`http://localhost:8000/api/v1/campaigns/quotas?organization_id=${organizationId}`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      
      if (response.ok) {
        const data = await response.json();
        setQuotaInfo(data.quotas);
      }
    } catch (err) {
      console.error('Error fetching quotas:', err);
    }
  };

  const fetchCampaigns = async () => {
    if (!organizationId) return;
    
    try {
      setLoading(true);
      setError(null);
      const response = await campaignApi.getCampaigns({
        organization_id: organizationId,
        sort_by: 'created_at',
        sort_order: 'desc'
      });
      // Backend returns { campaigns: [], total, page, pages }
      setCampaigns(response.data.campaigns || []);
    } catch (err: any) {
      console.error('Error fetching campaigns:', err);
      
      // Check if it's an authentication error
      if (err.response?.status === 401) {
        setError('Session expired. Please log out and log back in.');
      } else {
        setError(err.response?.data?.detail || 'Failed to load campaigns');
      }
      
      // Set empty array on error to prevent blank screen
      setCampaigns([]);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (organizationId) {
      fetchCampaigns();
      fetchQuotas();
    }
  }, [organizationId]);

  // Real-time polling for active campaigns (scheduled, running, sending)
  useEffect(() => {
    const activeCampaigns = campaigns.filter(c => 
      ['scheduled', 'running', 'sending'].includes(c.status)
    );

    if (activeCampaigns.length === 0) {
      return; // No active campaigns, no need to poll
    }

    // Poll every 5 seconds for faster status updates
    const pollInterval = setInterval(async () => {
      // Fetch all campaigns to catch status changes
      fetchCampaigns();
      
      // Also poll individual campaign details for active ones
      for (const campaign of activeCampaigns) {
        try {
          const response = await campaignApi.getCampaignStatus(campaign.id);
          const statusData = response.data;

          // Update campaign in state if data changed
          setCampaigns(prevCampaigns => 
            prevCampaigns.map(c => 
              c.id === campaign.id 
                ? {
                    ...c,
                    status: statusData.status as Campaign['status'],
                    emails_sent: statusData.emails_sent,
                    emails_opened: statusData.emails_opened,
                    emails_clicked: statusData.emails_clicked,
                    total_recipients: statusData.total_recipients
                  }
                : c
            )
          );

          // If campaign completed, stop polling for it
          if (statusData.status === 'completed' || statusData.status === 'paused') {
            console.log(`Campaign ${campaign.id} ${statusData.status}, will stop polling on next cycle`);
          }
        } catch (err) {
          console.error(`Error polling campaign ${campaign.id}:`, err);
        }
      }
    }, 5000); // Poll every 5 seconds

    // Cleanup interval on unmount or when campaigns change
    return () => {
      clearInterval(pollInterval);
    };
  }, [campaigns]); // Re-run when campaigns change

  const handleCreateCampaignClick = () => {
    if (quotaInfo?.campaigns.exceeded) {
      setShowQuotaWarning(true);
    } else {
      setShowCreateWizard(true);
    }
  };

  const getStatusColor = (status: Campaign['status']) => {
    const colors = {
      draft: 'bg-gray-100 text-gray-800',
      scheduled: 'bg-blue-100 text-blue-800',
      sending: 'bg-purple-100 text-purple-800 animate-pulse',
      running: 'bg-purple-100 text-purple-800 animate-pulse',
      completed: 'bg-green-100 text-green-800',
      paused: 'bg-orange-100 text-orange-800',
      cancelled: 'bg-red-100 text-red-800'
    };
    return colors[status] || 'bg-gray-100 text-gray-800';
  };

  const getStatusIcon = (status: Campaign['status']) => {
    const icons = {
      draft: Edit,
      scheduled: Clock,
      sending: Send,
      running: Send,
      completed: CheckCircle,
      paused: Pause,
      cancelled: XCircle
    };
    const Icon = icons[status];
    return Icon ? <Icon className="h-4 w-4" /> : null;
  };

  const calculateOpenRate = (campaign: Campaign) => {
    const sent = campaign.emails_sent || 0;
    const opened = campaign.emails_opened || 0;
    if (sent === 0) return 0;
    return Math.round((opened / sent) * 100);
  };

  const calculateClickRate = (campaign: Campaign) => {
    const opened = campaign.emails_opened || 0;
    const clicked = campaign.emails_clicked || 0;
    if (opened === 0) return 0;
    return Math.round((clicked / opened) * 100);
  };

  const totalStats = {
    total: campaigns.length,
    active: campaigns.filter(c => c.status === 'sending' || c.status === 'running').length,
    completed: campaigns.filter(c => c.status === 'completed').length,
    totalSent: campaigns.reduce((sum, c) => sum + (c.emails_sent || 0), 0),
    totalOpened: campaigns.reduce((sum, c) => sum + (c.emails_opened || 0), 0),
    totalClicked: campaigns.reduce((sum, c) => sum + (c.emails_clicked || 0), 0)
  };

  const avgOpenRate = totalStats.totalSent > 0 
    ? Math.round((totalStats.totalOpened / totalStats.totalSent) * 100) 
    : 0;

  const handleSaveCampaign = async (campaignData: any) => {
    try {
      if (!organizationId) {
        alert('No organization found. Please create an organization first.');
        return;
      }

      // Build campaign payload - only include email_template_id if it exists
      const payload: any = {
        name: campaignData.name,
        subject: campaignData.subject,
        body: campaignData.body,
        organization_id: organizationId,
        target_lead_ids: JSON.stringify(campaignData.selectedLeads),
        scheduled_at: campaignData.scheduledAt,
        send_immediately: campaignData.sendImmediately || false,
        campaign_type: 'one_time'
      };

      // Only include email_template_id if a template was selected
      if (campaignData.templateId) {
        payload.email_template_id = campaignData.templateId;
      }

      const response = await campaignApi.createCampaign(payload);
      
      // Close wizard first
      setShowCreateWizard(false);
      
      // Show success message
      alert('Campaign created successfully!');
      
      // Small delay to ensure database commit, then refresh list
      setTimeout(() => {
        fetchCampaigns();
      }, 500);
    } catch (err: any) {
      console.error('Error creating campaign:', err);
      const errorMessage = err.response?.data?.detail || err.message || 'Failed to create campaign';
      alert(errorMessage);
      throw err;
    }
  };

  const handleDeleteCampaign = async (id: number) => {
    if (window.confirm('Are you sure you want to delete this campaign?')) {
      try {
        await campaignApi.deleteCampaign(id);
        setCampaigns(campaigns.filter(c => c.id !== id));
      } catch (err: any) {
        console.error('Error deleting campaign:', err);
        alert(err.response?.data?.detail || 'Failed to delete campaign');
      }
    }
  };

  const handlePauseCampaign = async (id: number) => {
    try {
      await campaignApi.pauseCampaign(id);
      // Refresh campaigns list
      fetchCampaigns();
    } catch (err: any) {
      console.error('Error pausing campaign:', err);
      alert(err.response?.data?.detail || 'Failed to pause campaign');
    }
  };

  const handleResumeCampaign = async (id: number) => {
    try {
      await campaignApi.resumeCampaign(id);
      // Refresh campaigns list
      fetchCampaigns();
    } catch (err: any) {
      console.error('Error resuming campaign:', err);
      alert(err.response?.data?.detail || 'Failed to resume campaign');
    }
  };

  const handleSendCampaign = async (id: number) => {
    if (window.confirm('Are you sure you want to send this campaign now?')) {
      try {
        await campaignApi.sendCampaign(id);
        // Refresh campaigns list
        fetchCampaigns();
      } catch (err: any) {
        console.error('Error sending campaign:', err);
        alert(err.response?.data?.detail || 'Failed to send campaign');
      }
    }
  };

  return (
    <DashboardLayout>
      <div className="space-y-6">
        {/* Header */}
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">Email Campaigns</h1>
            <p className="text-gray-600 mt-1">
              Create and manage your email marketing campaigns
            </p>
          </div>
          <div className="flex items-center gap-3">
            {quotaInfo && (
              <div className="text-sm text-gray-600">
                Campaigns: <span className={quotaInfo.campaigns.exceeded ? 'text-red-600 font-semibold' : 'font-medium'}>
                  {quotaInfo.campaigns.current}/{quotaInfo.campaigns.limit}
                </span>
              </div>
            )}
            <Button 
              onClick={handleCreateCampaignClick} 
              className="flex items-center gap-2"
              disabled={quotaInfo?.campaigns.exceeded}
            >
              <Plus className="h-4 w-4" />
              {quotaInfo?.campaigns.exceeded ? 'Quota Exceeded' : 'Create Campaign'}
            </Button>
          </div>
        </div>

        {/* Stats Cards */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <Card>
            <CardContent className="pt-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-600">Total Campaigns</p>
                  <p className="text-2xl font-bold text-gray-900">{totalStats.total}</p>
                </div>
                <Send className="h-8 w-8 text-blue-600" />
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardContent className="pt-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-600">Emails Sent</p>
                  <p className="text-2xl font-bold text-gray-900">{totalStats.totalSent}</p>
                </div>
                <Mail className="h-8 w-8 text-green-600" />
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardContent className="pt-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-600">Avg Open Rate</p>
                  <p className="text-2xl font-bold text-gray-900">{avgOpenRate}%</p>
                </div>
                <TrendingUp className="h-8 w-8 text-purple-600" />
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardContent className="pt-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-600">Active Campaigns</p>
                  <p className="text-2xl font-bold text-gray-900">{totalStats.active}</p>
                </div>
                <Play className="h-8 w-8 text-orange-600" />
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Error Display */}
        {error && (
          <Card className="border-red-200 bg-red-50">
            <CardContent className="pt-6">
              <div className="flex items-center gap-3">
                <AlertCircle className="h-5 w-5 text-red-600" />
                <div className="flex-1">
                  <p className="text-sm font-medium text-red-900">Error loading campaigns</p>
                  <p className="text-sm text-red-700">{error}</p>
                </div>
                <div className="flex gap-2">
                  {error.includes('No organization found') && (
                    <Button 
                      size="sm" 
                      onClick={handleCreateOrganization}
                      disabled={creatingOrg}
                    >
                      {creatingOrg ? 'Creating...' : 'Create Organization'}
                    </Button>
                  )}
                  <Button variant="outline" size="sm" onClick={fetchCampaigns}>
                    Retry
                  </Button>
                </div>
              </div>
            </CardContent>
          </Card>
        )}

        {/* Campaigns List */}
        {loading ? (
          <div className="text-center py-12">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
            <p className="text-gray-600 mt-4">Loading campaigns...</p>
          </div>
        ) : campaigns.length === 0 ? (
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
              console.log('Campaign:', campaign.name, 'Status:', campaign.status, 'Type:', typeof campaign.status);
              return (
              <Card key={campaign.id} className="hover:shadow-lg transition-shadow">
                <CardContent className="pt-6">
                  <div className="flex items-start justify-between">
                    {/* Campaign Info */}
                    <div className="flex-1">
                      <div className="flex items-center gap-3 mb-2">
                        <h3 className="text-lg font-semibold text-gray-900">{campaign.name}</h3>
                        <span className={`inline-flex items-center gap-1 px-2 py-1 text-xs rounded-full ${getStatusColor(campaign.status)}`}>
                          {getStatusIcon(campaign.status)}
                          {campaign.status}
                        </span>
                      </div>
                      <p className="text-sm text-gray-600 mb-3">
                        <strong>Subject:</strong> {campaign.subject}
                      </p>

                      {/* Progress Bar for Running Campaigns */}
                      {(campaign.status === 'running' || campaign.status === 'sending') && campaign.total_recipients > 0 && (
                        <div className="mb-4">
                          <div className="flex justify-between items-center mb-1">
                            <span className="text-xs font-medium text-blue-600">Sending Progress</span>
                            <span className="text-xs font-medium text-blue-600">
                              {Math.round((campaign.emails_sent / campaign.total_recipients) * 100)}%
                            </span>
                          </div>
                          <div className="w-full bg-gray-200 rounded-full h-2">
                            <div 
                              className="bg-blue-600 h-2 rounded-full transition-all duration-500"
                              style={{ width: `${Math.min((campaign.emails_sent / campaign.total_recipients) * 100, 100)}%` }}
                            />
                          </div>
                          <p className="text-xs text-gray-500 mt-1">
                            {campaign.emails_sent} of {campaign.total_recipients} emails sent
                          </p>
                        </div>
                      )}

                      {/* Stats Grid */}
                      <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
                        <div>
                          <p className="text-xs text-gray-500">Recipients</p>
                          <p className="text-lg font-semibold text-gray-900">{campaign.total_recipients}</p>
                        </div>
                        <div>
                          <p className="text-xs text-gray-500">Sent</p>
                          <p className="text-lg font-semibold text-gray-900">{campaign.emails_sent || 0}</p>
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
                            {!campaign.send_immediately && campaign.scheduled_at ? 'Scheduled' : 'Created'}
                          </p>
                          <p className="text-sm text-gray-900">
                            {new Date(
                              !campaign.send_immediately && campaign.scheduled_at 
                                ? campaign.scheduled_at 
                                : campaign.created_at
                            ).toLocaleDateString()}
                          </p>
                        </div>
                      </div>
                    </div>

                    {/* Actions */}
                    <div className="flex items-center gap-2 ml-4">
                      <Button 
                        variant="outline" 
                        size="sm"
                        title="View details"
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
                            variant="default" 
                            size="sm"
                            onClick={() => handleSendCampaign(campaign.id)}
                          >
                            <Send className="h-4 w-4 mr-1" />
                            Send
                          </Button>
                        </>
                      )}
                      {(campaign.status === 'sending' || campaign.status === 'running') && (
                        <Button 
                          variant="outline" 
                          size="sm"
                          title="Pause campaign"
                          onClick={() => handlePauseCampaign(campaign.id)}
                        >
                          <Pause className="h-4 w-4" />
                        </Button>
                      )}
                      {campaign.status === 'paused' && (
                        <Button 
                          variant="default" 
                          size="sm"
                          title="Resume campaign"
                          onClick={() => handleResumeCampaign(campaign.id)}
                        >
                          <Play className="h-4 w-4" />
                        </Button>
                      )}
                      <Button 
                        variant="outline" 
                        size="sm" 
                        className="text-red-600 hover:text-red-700 hover:bg-red-50"
                        title="Delete campaign"
                        onClick={() => handleDeleteCampaign(campaign.id)}
                      >
                        <Trash2 className="h-4 w-4" />
                      </Button>
                    </div>
                  </div>
                </CardContent>
              </Card>
            )})}
          </div>
        )}

        {/* Campaign Creation Wizard */}
        <CampaignWizard
          isOpen={showCreateWizard}
          onClose={() => {
            setShowCreateWizard(false);
            setPreSelectedLeads([]); // Clear pre-selected leads when closing
          }}
          onSave={handleSaveCampaign}
          preSelectedLeads={preSelectedLeads}
          organizationId={organizationId}
        />

        {/* Campaign Analytics Modal */}
        {analyticsOpen && selectedCampaignId && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
            <div className="bg-white rounded-lg max-w-7xl w-full max-h-[90vh] overflow-y-auto">
              {/* Header */}
              <div className="sticky top-0 bg-white border-b border-gray-200 px-6 py-4 flex items-center justify-between">
                <h2 className="text-2xl font-bold text-gray-900">Campaign Analytics</h2>
                <button
                  onClick={() => {
                    setAnalyticsOpen(false);
                    setSelectedCampaignId(null);
                  }}
                  className="text-gray-400 hover:text-gray-600 transition-colors"
                >
                  <svg className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                  </svg>
                </button>
              </div>

              {/* Content */}
              <div className="p-6">
                <CampaignAnalytics
                  campaignId={selectedCampaignId}
                  organizationId={organizationId!}
                />
              </div>
            </div>
          </div>
        )}

        {/* Quota Warning Modal */}
        {showQuotaWarning && quotaInfo && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
            <div className="bg-white rounded-lg max-w-md w-full p-6">
              <div className="flex items-start gap-4">
                <div className="flex-shrink-0">
                  <AlertCircle className="h-12 w-12 text-red-600" />
                </div>
                <div className="flex-1">
                  <h3 className="text-lg font-semibold text-gray-900 mb-2">
                    Campaign Limit Reached
                  </h3>
                  <p className="text-gray-600 mb-4">
                    You've reached your campaign limit ({quotaInfo.campaigns.current}/{quotaInfo.campaigns.limit}). 
                    Upgrade your package to create more campaigns.
                  </p>
                  <div className="flex gap-3">
                    <Button 
                      onClick={() => window.location.href = '/packages'}
                      className="flex-1"
                    >
                      Upgrade Now
                    </Button>
                    <Button 
                      onClick={() => setShowQuotaWarning(false)}
                      variant="outline"
                      className="flex-1"
                    >
                      Close
                    </Button>
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </DashboardLayout>
  );
};

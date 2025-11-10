import React, { useState, useEffect } from 'react';
import { 
  TrendingUp, TrendingDown, Mail, Eye, MousePointer, 
  AlertCircle, UserX, BarChart3, Calendar, Clock 
} from 'lucide-react';
import { API_URL } from '../lib/api';

interface CampaignAnalyticsProps {
  campaignId: number;
  organizationId: number;
}

interface CampaignStats {
  total_recipients: number;
  emails_sent: number;
  emails_delivered: number;
  emails_opened: number;
  emails_clicked: number;
  emails_bounced: number;
  emails_unsubscribed: number;
  delivery_rate: number;
  open_rate: number;
  click_rate: number;
  bounce_rate: number;
  unsubscribe_rate: number;
}

interface EmailSend {
  id: number;
  tracking_id: string;
  recipient_email: string;
  recipient_name: string;
  status: string;
  sent_at: string;
  opened_at: string | null;
  first_clicked_at: string | null;
  open_count: number;
  click_count: number;
}

export const CampaignAnalytics: React.FC<CampaignAnalyticsProps> = ({
  campaignId,
  organizationId
}) => {
  const [stats, setStats] = useState<CampaignStats | null>(null);
  const [emailSends, setEmailSends] = useState<EmailSend[]>([]);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState<'overview' | 'recipients'>('overview');

  useEffect(() => {
    fetchCampaignAnalytics();
  }, [campaignId]);

  const fetchCampaignAnalytics = async () => {
    try {
      setLoading(true);
      
      // Fetch campaign details (which includes stats)
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      const response = await fetch(`${API_URL}/campaigns/${campaignId}`, {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });
      
      if (response.ok) {
        const campaign = await response.json();
        setStats({
          total_recipients: campaign.total_recipients || 0,
          emails_sent: campaign.emails_sent || 0,
          emails_delivered: campaign.emails_delivered || 0,
          emails_opened: campaign.emails_opened || 0,
          emails_clicked: campaign.emails_clicked || 0,
          emails_bounced: campaign.emails_bounced || 0,
          emails_unsubscribed: campaign.emails_unsubscribed || 0,
          delivery_rate: campaign.delivery_rate || 0,
          open_rate: campaign.open_rate || 0,
          click_rate: campaign.click_rate || 0,
          bounce_rate: campaign.bounce_rate || 0,
          unsubscribe_rate: campaign.unsubscribe_rate || 0
        });
      }

      // Fetch email sends
      const sendsResponse = await fetch(
        `${API_URL}/email-tracking/campaign/${campaignId}/sends`,
        {
          headers: {
            'Authorization': `Bearer ${token}`
          }
        }
      );
      
      if (sendsResponse.ok) {
        const sendsData = await sendsResponse.json();
        console.log('[CampaignAnalytics] Email sends response:', sendsData);
        setEmailSends(sendsData.email_sends || []);
      } else {
        console.error('[CampaignAnalytics] Failed to fetch email sends:', sendsResponse.status, await sendsResponse.text());
      }
      
    } catch (error) {
      console.error('Error fetching campaign analytics:', error);
    } finally {
      setLoading(false);
    }
  };

  const StatCard = ({ 
    icon: Icon, 
    label, 
    value, 
    percentage, 
    trend, 
    color 
  }: { 
    icon: any; 
    label: string; 
    value: number; 
    percentage?: number; 
    trend?: 'up' | 'down'; 
    color: string;
  }) => (
    <div className="bg-white rounded-lg shadow p-6">
      <div className="flex items-center justify-between mb-4">
        <div className={`p-3 rounded-lg ${color}`}>
          <Icon className="h-6 w-6 text-white" />
        </div>
        {trend && (
          <div className={`flex items-center gap-1 text-sm ${
            trend === 'up' ? 'text-green-600' : 'text-red-600'
          }`}>
            {trend === 'up' ? <TrendingUp className="h-4 w-4" /> : <TrendingDown className="h-4 w-4" />}
          </div>
        )}
      </div>
      <div>
        <p className="text-2xl font-bold text-gray-900">{value.toLocaleString()}</p>
        <p className="text-sm text-gray-600 mt-1">{label}</p>
        {percentage !== undefined && (
          <p className="text-lg font-semibold text-blue-600 mt-2">{percentage.toFixed(1)}%</p>
        )}
      </div>
    </div>
  );

  const getStatusColor = (status: string) => {
    const colors: Record<string, string> = {
      sent: 'bg-blue-100 text-blue-800',
      delivered: 'bg-green-100 text-green-800',
      opened: 'bg-purple-100 text-purple-800',
      clicked: 'bg-indigo-100 text-indigo-800',
      bounced: 'bg-red-100 text-red-800',
      failed: 'bg-gray-100 text-gray-800',
      unsubscribed: 'bg-orange-100 text-orange-800'
    };
    return colors[status] || 'bg-gray-100 text-gray-800';
  };

  const formatDate = (dateString: string | null) => {
    if (!dateString) return 'N/A';
    return new Date(dateString).toLocaleString();
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center p-12">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  if (!stats) {
    return (
      <div className="text-center p-12">
        <p className="text-gray-600">No analytics data available</p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Tabs */}
      <div className="border-b border-gray-200">
        <nav className="flex gap-4">
          <button
            onClick={() => setActiveTab('overview')}
            className={`px-4 py-2 border-b-2 font-medium transition-colors ${
              activeTab === 'overview'
                ? 'border-blue-600 text-blue-600'
                : 'border-transparent text-gray-600 hover:text-gray-900'
            }`}
          >
            <BarChart3 className="h-4 w-4 inline mr-2" />
            Overview
          </button>
          <button
            onClick={() => setActiveTab('recipients')}
            className={`px-4 py-2 border-b-2 font-medium transition-colors ${
              activeTab === 'recipients'
                ? 'border-blue-600 text-blue-600'
                : 'border-transparent text-gray-600 hover:text-gray-900'
            }`}
          >
            <Mail className="h-4 w-4 inline mr-2" />
            Recipients ({emailSends.length})
          </button>
        </nav>
      </div>

      {/* Overview Tab */}
      {activeTab === 'overview' && (
        <div className="space-y-6">
          {/* Key Metrics */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            <StatCard
              icon={Mail}
              label="Emails Sent"
              value={stats.emails_sent}
              color="bg-blue-600"
            />
            <StatCard
              icon={Eye}
              label="Opened"
              value={stats.emails_opened}
              percentage={stats.open_rate}
              trend={stats.open_rate > 20 ? 'up' : 'down'}
              color="bg-purple-600"
            />
            <StatCard
              icon={MousePointer}
              label="Clicked"
              value={stats.emails_clicked}
              percentage={stats.click_rate}
              trend={stats.click_rate > 10 ? 'up' : 'down'}
              color="bg-indigo-600"
            />
            <StatCard
              icon={AlertCircle}
              label="Bounced"
              value={stats.emails_bounced}
              percentage={stats.bounce_rate}
              trend={stats.bounce_rate < 5 ? 'up' : 'down'}
              color="bg-red-600"
            />
          </div>

          {/* Performance Rates */}
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Performance Rates</h3>
            <div className="space-y-4">
              {/* Delivery Rate */}
              <div>
                <div className="flex items-center justify-between mb-2">
                  <span className="text-sm font-medium text-gray-700">Delivery Rate</span>
                  <span className="text-sm font-bold text-gray-900">{stats.delivery_rate.toFixed(1)}%</span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2">
                  <div 
                    className="bg-green-600 h-2 rounded-full transition-all duration-500"
                    style={{ width: `${stats.delivery_rate}%` }}
                  />
                </div>
              </div>

              {/* Open Rate */}
              <div>
                <div className="flex items-center justify-between mb-2">
                  <span className="text-sm font-medium text-gray-700">Open Rate</span>
                  <span className="text-sm font-bold text-gray-900">{stats.open_rate.toFixed(1)}%</span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2">
                  <div 
                    className="bg-purple-600 h-2 rounded-full transition-all duration-500"
                    style={{ width: `${stats.open_rate}%` }}
                  />
                </div>
              </div>

              {/* Click Rate */}
              <div>
                <div className="flex items-center justify-between mb-2">
                  <span className="text-sm font-medium text-gray-700">Click Rate</span>
                  <span className="text-sm font-bold text-gray-900">{stats.click_rate.toFixed(1)}%</span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2">
                  <div 
                    className="bg-indigo-600 h-2 rounded-full transition-all duration-500"
                    style={{ width: `${stats.click_rate}%` }}
                  />
                </div>
              </div>

              {/* Bounce Rate */}
              <div>
                <div className="flex items-center justify-between mb-2">
                  <span className="text-sm font-medium text-gray-700">Bounce Rate</span>
                  <span className="text-sm font-bold text-gray-900">{stats.bounce_rate.toFixed(1)}%</span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2">
                  <div 
                    className="bg-red-600 h-2 rounded-full transition-all duration-500"
                    style={{ width: `${stats.bounce_rate}%` }}
                  />
                </div>
              </div>

              {/* Unsubscribe Rate */}
              <div>
                <div className="flex items-center justify-between mb-2">
                  <span className="text-sm font-medium text-gray-700">Unsubscribe Rate</span>
                  <span className="text-sm font-bold text-gray-900">{stats.unsubscribe_rate.toFixed(1)}%</span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2">
                  <div 
                    className="bg-orange-600 h-2 rounded-full transition-all duration-500"
                    style={{ width: `${stats.unsubscribe_rate}%` }}
                  />
                </div>
              </div>
            </div>
          </div>

          {/* Engagement Summary */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div className="bg-white rounded-lg shadow p-6">
              <div className="flex items-center gap-3 mb-2">
                <div className="p-2 bg-green-100 rounded-lg">
                  <Mail className="h-5 w-5 text-green-600" />
                </div>
                <h4 className="font-semibold text-gray-900">Delivered</h4>
              </div>
              <p className="text-3xl font-bold text-gray-900">{stats.emails_delivered}</p>
              <p className="text-sm text-gray-600 mt-1">
                out of {stats.emails_sent} sent
              </p>
            </div>

            <div className="bg-white rounded-lg shadow p-6">
              <div className="flex items-center gap-3 mb-2">
                <div className="p-2 bg-purple-100 rounded-lg">
                  <Eye className="h-5 w-5 text-purple-600" />
                </div>
                <h4 className="font-semibold text-gray-900">Engagement</h4>
              </div>
              <p className="text-3xl font-bold text-gray-900">
                {((stats.emails_opened / stats.emails_sent) * 100 || 0).toFixed(1)}%
              </p>
              <p className="text-sm text-gray-600 mt-1">
                {stats.emails_opened} opened
              </p>
            </div>

            <div className="bg-white rounded-lg shadow p-6">
              <div className="flex items-center gap-3 mb-2">
                <div className="p-2 bg-indigo-100 rounded-lg">
                  <MousePointer className="h-5 w-5 text-indigo-600" />
                </div>
                <h4 className="font-semibold text-gray-900">Clicks</h4>
              </div>
              <p className="text-3xl font-bold text-gray-900">
                {((stats.emails_clicked / stats.emails_opened) * 100 || 0).toFixed(1)}%
              </p>
              <p className="text-sm text-gray-600 mt-1">
                {stats.emails_clicked} clicks
              </p>
            </div>
          </div>
        </div>
      )}

      {/* Recipients Tab */}
      {activeTab === 'recipients' && (
        <div className="bg-white rounded-lg shadow overflow-hidden">
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Recipient
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Status
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Sent At
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Opened
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Clicks
                  </th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {emailSends.length === 0 ? (
                  <tr>
                    <td colSpan={5} className="px-6 py-12 text-center text-gray-500">
                      No email sends yet
                    </td>
                  </tr>
                ) : (
                  emailSends.map((send) => (
                    <tr key={send.id} className="hover:bg-gray-50">
                      <td className="px-6 py-4 whitespace-nowrap">
                        <div>
                          <div className="text-sm font-medium text-gray-900">
                            {send.recipient_name || 'N/A'}
                          </div>
                          <div className="text-sm text-gray-500">{send.recipient_email}</div>
                        </div>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <span className={`px-2 py-1 inline-flex text-xs leading-5 font-semibold rounded-full ${getStatusColor(send.status)}`}>
                          {send.status}
                        </span>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        <div className="flex items-center gap-1">
                          <Clock className="h-4 w-4" />
                          {formatDate(send.sent_at)}
                        </div>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        {send.opened_at ? (
                          <div className="text-sm">
                            <div className="text-green-600 font-medium">
                              <Eye className="h-4 w-4 inline mr-1" />
                              {send.open_count}x
                            </div>
                            <div className="text-gray-500 text-xs">{formatDate(send.opened_at)}</div>
                          </div>
                        ) : (
                          <span className="text-gray-400">Not opened</span>
                        )}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        {send.first_clicked_at ? (
                          <div className="text-sm">
                            <div className="text-indigo-600 font-medium">
                              <MousePointer className="h-4 w-4 inline mr-1" />
                              {send.click_count}x
                            </div>
                            <div className="text-gray-500 text-xs">{formatDate(send.first_clicked_at)}</div>
                          </div>
                        ) : (
                          <span className="text-gray-400">No clicks</span>
                        )}
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
};

import React, { useEffect, useState } from 'react';
import { DashboardLayout } from '../components/layout/DashboardLayout';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { 
  Clock, Mail, Send, CheckCircle, XCircle, 
  Calendar, TrendingUp, Users, RefreshCw 
} from 'lucide-react';

interface FollowUpStats {
  total_emails: number;
  needing_first_followup: number;
  needing_second_followup: number;
  followup_1_sent: number;
  followup_2_sent: number;
  response_rate_after_followup: number;
}

interface EmailSend {
  id: number;
  recipient_email: string;
  recipient_name: string;
  subject: string;
  sent_at: string;
  status: string;
  campaign_id: number;
  campaign_name: string;
  days_since_sent: number;
  followup_status: 'pending_first' | 'pending_second' | 'completed' | 'responded';
}

export function FollowUps() {
  const [stats, setStats] = useState<FollowUpStats | null>(null);
  const [pendingFollowUps, setPendingFollowUps] = useState<EmailSend[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [activeTab, setActiveTab] = useState<'first' | 'second' | 'completed'>('first');

  useEffect(() => {
    fetchFollowUpData();
  }, []);

  const fetchFollowUpData = async () => {
    try {
      setLoading(true);
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      
      if (!token) {
        console.warn('No authentication token found');
        setStats({
          total_emails: 0,
          needing_first_followup: 0,
          needing_second_followup: 0,
          followup_1_sent: 0,
          followup_2_sent: 0,
          response_rate_after_followup: 0
        });
        return;
      }
      
      // Fetch stats
      const statsResponse = await fetch('http://localhost:8000/api/v1/followups/stats', {
        headers: { 
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        }
      });
      
      if (statsResponse.ok) {
        const statsData = await statsResponse.json();
        setStats(statsData);
      } else {
        console.error('Stats fetch failed:', statsResponse.status, await statsResponse.text());
        // Set default stats
        setStats({
          total_emails: 0,
          needing_first_followup: 0,
          needing_second_followup: 0,
          followup_1_sent: 0,
          followup_2_sent: 0,
          response_rate_after_followup: 0
        });
      }

      // Fetch pending follow-ups
      const followupsResponse = await fetch('http://localhost:8000/api/v1/followups/pending', {
        headers: { 
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        }
      });
      
      if (followupsResponse.ok) {
        const followupsData = await followupsResponse.json();
        setPendingFollowUps(followupsData.email_sends || []);
      } else {
        console.error('Pending followups fetch failed:', followupsResponse.status);
      }
      
    } catch (error) {
      console.error('Error fetching follow-up data:', error);
      // Set default stats on error
      setStats({
        total_emails: 0,
        needing_first_followup: 0,
        needing_second_followup: 0,
        followup_1_sent: 0,
        followup_2_sent: 0,
        response_rate_after_followup: 0
      });
    } finally {
      setLoading(false);
    }
  };

  const handleRefresh = async () => {
    setRefreshing(true);
    await fetchFollowUpData();
    setRefreshing(false);
  };

  const handleManualFollowUp = async (emailSendId: number, followupNumber: number) => {
    try {
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      const response = await fetch('http://localhost:8000/api/v1/followups/send-now', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({
          email_send_id: emailSendId,
          followup_number: followupNumber
        })
      });

      if (response.ok) {
        alert('Follow-up sent successfully!');
        fetchFollowUpData();
      } else {
        alert('Failed to send follow-up');
      }
    } catch (error) {
      console.error('Error sending follow-up:', error);
      alert('Error sending follow-up');
    }
  };

  const getStatusColor = (status: string) => {
    const colors: Record<string, string> = {
      pending_first: 'bg-yellow-100 text-yellow-800',
      pending_second: 'bg-orange-100 text-orange-800',
      completed: 'bg-gray-100 text-gray-800',
      responded: 'bg-green-100 text-green-800'
    };
    return colors[status] || 'bg-gray-100 text-gray-800';
  };

  const filteredFollowUps = pendingFollowUps.filter(email => {
    if (activeTab === 'first') return email.followup_status === 'pending_first';
    if (activeTab === 'second') return email.followup_status === 'pending_second';
    return email.followup_status === 'completed';
  });

  if (loading) {
    return (
      <DashboardLayout>
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
        </div>
      </DashboardLayout>
    );
  }

  return (
    <DashboardLayout>
      <div className="space-y-6">
        {/* Header */}
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">Follow-Ups</h1>
            <p className="text-gray-600 mt-1">Automated follow-up email management</p>
          </div>
          <Button
            onClick={handleRefresh}
            disabled={refreshing}
            variant="outline"
          >
            <RefreshCw className={`h-4 w-4 mr-2 ${refreshing ? 'animate-spin' : ''}`} />
            Refresh
          </Button>
        </div>

        {/* Stats Cards */}
        {stats && (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            <Card 
              className="cursor-pointer hover:shadow-lg transition-shadow"
              onClick={() => setActiveTab('first')}
            >
              <CardContent className="pt-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm text-gray-600">Pending First Follow-Up</p>
                    <p className="text-3xl font-bold text-yellow-600 mt-2">
                      {stats.needing_first_followup || 0}
                    </p>
                  </div>
                  <div className="p-3 bg-yellow-100 rounded-lg">
                    <Clock className="h-6 w-6 text-yellow-600" />
                  </div>
                </div>
              </CardContent>
            </Card>

            <Card 
              className="cursor-pointer hover:shadow-lg transition-shadow"
              onClick={() => setActiveTab('second')}
            >
              <CardContent className="pt-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm text-gray-600">Pending Second Follow-Up</p>
                    <p className="text-3xl font-bold text-orange-600 mt-2">
                      {stats.needing_second_followup || 0}
                    </p>
                  </div>
                  <div className="p-3 bg-orange-100 rounded-lg">
                    <Calendar className="h-6 w-6 text-orange-600" />
                  </div>
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardContent className="pt-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm text-gray-600">Follow-Ups Sent</p>
                    <p className="text-3xl font-bold text-blue-600 mt-2">
                      {(stats.followup_1_sent || 0) + (stats.followup_2_sent || 0)}
                    </p>
                  </div>
                  <div className="p-3 bg-blue-100 rounded-lg">
                    <Send className="h-6 w-6 text-blue-600" />
                  </div>
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardContent className="pt-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm text-gray-600">Response Rate</p>
                    <p className="text-3xl font-bold text-green-600 mt-2">
                      {stats.response_rate_after_followup != null && !isNaN(stats.response_rate_after_followup) 
                        ? `${stats.response_rate_after_followup.toFixed(1)}%` 
                        : '0%'}
                    </p>
                  </div>
                  <div className="p-3 bg-green-100 rounded-lg">
                    <TrendingUp className="h-6 w-6 text-green-600" />
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>
        )}

        {/* Follow-Up Timeline */}
        <Card>
          <CardHeader>
            <CardTitle>Follow-Up Schedule</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              <div className="flex items-start gap-4">
                <div className="flex-shrink-0 w-12 h-12 bg-blue-100 rounded-full flex items-center justify-center">
                  <Mail className="h-6 w-6 text-blue-600" />
                </div>
                <div className="flex-1">
                  <h4 className="font-semibold text-gray-900">Initial Email</h4>
                  <p className="text-sm text-gray-600">Campaign email sent to lead</p>
                </div>
                <div className="text-sm text-gray-500">Day 0</div>
              </div>

              <div className="ml-6 border-l-2 border-gray-200 h-8"></div>

              <div className="flex items-start gap-4">
                <div className="flex-shrink-0 w-12 h-12 bg-yellow-100 rounded-full flex items-center justify-center">
                  <Clock className="h-6 w-6 text-yellow-600" />
                </div>
                <div className="flex-1">
                  <h4 className="font-semibold text-gray-900">First Follow-Up</h4>
                  <p className="text-sm text-gray-600">Sent if no response after 4 days</p>
                </div>
                <div className="text-sm text-gray-500">Day 4</div>
              </div>

              <div className="ml-6 border-l-2 border-gray-200 h-8"></div>

              <div className="flex items-start gap-4">
                <div className="flex-shrink-0 w-12 h-12 bg-orange-100 rounded-full flex items-center justify-center">
                  <Calendar className="h-6 w-6 text-orange-600" />
                </div>
                <div className="flex-1">
                  <h4 className="font-semibold text-gray-900">Second Follow-Up</h4>
                  <p className="text-sm text-gray-600">Final follow-up after 11 days total</p>
                </div>
                <div className="text-sm text-gray-500">Day 11</div>
              </div>

              <div className="ml-6 border-l-2 border-gray-200 h-8"></div>

              <div className="flex items-start gap-4">
                <div className="flex-shrink-0 w-12 h-12 bg-gray-100 rounded-full flex items-center justify-center">
                  <XCircle className="h-6 w-6 text-gray-600" />
                </div>
                <div className="flex-1">
                  <h4 className="font-semibold text-gray-900">No Response</h4>
                  <p className="text-sm text-gray-600">Lead marked as cold if no response</p>
                </div>
                <div className="text-sm text-gray-500">Day 11+</div>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Pending Follow-Ups Table */}
        <Card>
          <CardHeader>
            <div className="flex items-center justify-between">
              <CardTitle>Pending Follow-Ups</CardTitle>
              <div className="flex gap-2">
                <button
                  onClick={() => setActiveTab('first')}
                  className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
                    activeTab === 'first'
                      ? 'bg-yellow-100 text-yellow-800'
                      : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
                  }`}
                >
                  First Follow-Up
                </button>
                <button
                  onClick={() => setActiveTab('second')}
                  className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
                    activeTab === 'second'
                      ? 'bg-orange-100 text-orange-800'
                      : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
                  }`}
                >
                  Second Follow-Up
                </button>
                <button
                  onClick={() => setActiveTab('completed')}
                  className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
                    activeTab === 'completed'
                      ? 'bg-green-100 text-green-800'
                      : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
                  }`}
                >
                  Completed
                </button>
              </div>
            </div>
          </CardHeader>
          <CardContent>
            {filteredFollowUps.length === 0 ? (
              <div className="text-center py-12">
                <Users className="h-12 w-12 text-gray-400 mx-auto mb-4" />
                <p className="text-gray-600">No pending follow-ups in this category</p>
              </div>
            ) : (
              <div className="overflow-x-auto">
                <table className="min-w-full divide-y divide-gray-200">
                  <thead className="bg-gray-50">
                    <tr>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                        Recipient
                      </th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                        Campaign
                      </th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                        Sent
                      </th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                        Days Ago
                      </th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                        Status
                      </th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                        Actions
                      </th>
                    </tr>
                  </thead>
                  <tbody className="bg-white divide-y divide-gray-200">
                    {filteredFollowUps.map((email) => (
                      <tr key={email.id} className="hover:bg-gray-50">
                        <td className="px-6 py-4 whitespace-nowrap">
                          <div>
                            <div className="text-sm font-medium text-gray-900">
                              {email.recipient_name || 'N/A'}
                            </div>
                            <div className="text-sm text-gray-500">{email.recipient_email}</div>
                          </div>
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                          {email.campaign_name}
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                          {new Date(email.sent_at).toLocaleDateString()}
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                          {email.days_since_sent} days
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap">
                          <span className={`px-2 py-1 inline-flex text-xs leading-5 font-semibold rounded-full ${getStatusColor(email.followup_status)}`}>
                            {email.followup_status.replace('_', ' ')}
                          </span>
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap text-sm">
                          {email.followup_status.startsWith('pending') && (
                            <Button
                              size="sm"
                              onClick={() => handleManualFollowUp(
                                email.id,
                                email.followup_status === 'pending_first' ? 1 : 2
                              )}
                            >
                              <Send className="h-4 w-4 mr-1" />
                              Send Now
                            </Button>
                          )}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </CardContent>
        </Card>

        {/* Info Box */}
        <Card>
          <CardContent className="pt-6">
            <div className="flex items-start gap-3">
              <div className="p-2 bg-blue-100 rounded-lg">
                <Mail className="h-5 w-5 text-blue-600" />
              </div>
              <div>
                <h4 className="font-semibold text-gray-900 mb-2">How Follow-Ups Work</h4>
                <ul className="text-sm text-gray-600 space-y-1">
                  <li>• <strong>Automatic:</strong> Follow-ups are sent automatically based on the schedule</li>
                  <li>• <strong>Smart:</strong> Follow-ups stop if the lead responds or engages</li>
                  <li>• <strong>Customizable:</strong> You can send follow-ups manually anytime</li>
                  <li>• <strong>Tracked:</strong> All follow-up activity is logged and analyzed</li>
                </ul>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </DashboardLayout>
  );
}

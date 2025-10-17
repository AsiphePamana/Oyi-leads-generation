import React, { useState, useEffect } from 'react';
import { DashboardLayout } from '../components/layout/DashboardLayout';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import {
  TrendingUp, TrendingDown, Mail, Users, Calendar,
  Download, Filter, BarChart3, PieChart, LineChart
} from 'lucide-react';

interface AnalyticsData {
  leads_generated: number;
  emails_sent: number;
  responses_received: number;
  meetings_scheduled: number;
  conversion_rate: number;
  avg_response_time: number;
  lead_sources: { source: string; count: number }[];
  email_performance: {
    sent: number;
    opened: number;
    clicked: number;
    replied: number;
  };
  timeline_data: {
    date: string;
    leads: number;
    emails: number;
    responses: number;
  }[];
}

export const Analytics: React.FC = () => {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [analytics, setAnalytics] = useState<AnalyticsData | null>(null);
  const [timeRange, setTimeRange] = useState<'week' | 'month' | 'year'>('month');
  const [startDate, setStartDate] = useState<string>('');

  useEffect(() => {
    fetchAnalytics();
  }, [timeRange, startDate]);

  const fetchAnalytics = async () => {
    setLoading(true);
    setError(null);

    try {
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      const params = new URLSearchParams();
      
      if (timeRange) params.append('time_range', timeRange);
      if (startDate) params.append('start_date', startDate);

      const response = await fetch(
        `http://localhost:8000/api/v1/analytics/dashboard?${params.toString()}`,
        {
          headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json'
          }
        }
      );

      if (!response.ok) {
        throw new Error('Failed to fetch analytics');
      }

      const data = await response.json();
      setAnalytics(data);
    } catch (err: any) {
      console.error('Error fetching analytics:', err);
      setError(err.message || 'Failed to load analytics');
      
      // Set mock data for development
      setAnalytics({
        leads_generated: 1250,
        emails_sent: 3420,
        responses_received: 456,
        meetings_scheduled: 89,
        conversion_rate: 13.3,
        avg_response_time: 2.5,
        lead_sources: [
          { source: 'Google Maps', count: 520 },
          { source: 'LinkedIn', count: 430 },
          { source: 'Facebook', count: 300 }
        ],
        email_performance: {
          sent: 3420,
          opened: 2145,
          clicked: 856,
          replied: 456
        },
        timeline_data: []
      });
    } finally {
      setLoading(false);
    }
  };

  const handleExport = async (format: 'excel' | 'pdf') => {
    try {
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      const response = await fetch(
        `http://localhost:8000/api/v1/analytics/export?format=${format}&time_range=${timeRange}`,
        {
          headers: {
            'Authorization': `Bearer ${token}`
          }
        }
      );

      if (!response.ok) {
        throw new Error('Export failed');
      }

      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `analytics-${timeRange}.${format}`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
    } catch (err: any) {
      console.error('Export error:', err);
      alert('Failed to export analytics');
    }
  };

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
            <h1 className="text-3xl font-bold text-gray-900">Analytics</h1>
            <p className="text-gray-600 mt-1">
              Track your performance and gain insights
            </p>
          </div>
          <div className="flex gap-2">
            <Button
              variant="outline"
              onClick={() => handleExport('excel')}
              className="flex items-center gap-2"
            >
              <Download className="h-4 w-4" />
              Export Excel
            </Button>
            <Button
              variant="outline"
              onClick={() => handleExport('pdf')}
              className="flex items-center gap-2"
            >
              <Download className="h-4 w-4" />
              Export PDF
            </Button>
          </div>
        </div>

        {/* Filters */}
        <Card>
          <CardContent className="pt-6">
            <div className="flex flex-col md:flex-row gap-4">
              {/* Time Range */}
              <div className="flex-1">
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Time Range
                </label>
                <select
                  value={timeRange}
                  onChange={(e) => setTimeRange(e.target.value as any)}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                >
                  <option value="week">Last 7 Days</option>
                  <option value="month">Last 30 Days</option>
                  <option value="year">Last 12 Months</option>
                </select>
              </div>

              {/* Start Date */}
              <div className="flex-1">
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Start Date (Optional)
                </label>
                <input
                  type="date"
                  value={startDate}
                  onChange={(e) => setStartDate(e.target.value)}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
              </div>
            </div>
          </CardContent>
        </Card>

        {/* KPI Cards */}
        {analytics && (
          <>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
              {/* Leads Generated */}
              <Card>
                <CardContent className="pt-6">
                  <div className="flex items-center justify-between">
                    <div>
                      <p className="text-sm text-gray-600">Leads Generated</p>
                      <p className="text-2xl font-bold text-gray-900 mt-1">
                        {analytics.leads_generated.toLocaleString()}
                      </p>
                      <div className="flex items-center gap-1 mt-2">
                        <TrendingUp className="h-4 w-4 text-green-600" />
                        <span className="text-sm text-green-600">+12.5%</span>
                      </div>
                    </div>
                    <Users className="h-8 w-8 text-blue-600" />
                  </div>
                </CardContent>
              </Card>

              {/* Emails Sent */}
              <Card>
                <CardContent className="pt-6">
                  <div className="flex items-center justify-between">
                    <div>
                      <p className="text-sm text-gray-600">Emails Sent</p>
                      <p className="text-2xl font-bold text-gray-900 mt-1">
                        {analytics.emails_sent.toLocaleString()}
                      </p>
                      <div className="flex items-center gap-1 mt-2">
                        <TrendingUp className="h-4 w-4 text-green-600" />
                        <span className="text-sm text-green-600">+8.3%</span>
                      </div>
                    </div>
                    <Mail className="h-8 w-8 text-purple-600" />
                  </div>
                </CardContent>
              </Card>

              {/* Responses Received */}
              <Card>
                <CardContent className="pt-6">
                  <div className="flex items-center justify-between">
                    <div>
                      <p className="text-sm text-gray-600">Responses</p>
                      <p className="text-2xl font-bold text-gray-900 mt-1">
                        {analytics.responses_received.toLocaleString()}
                      </p>
                      <div className="flex items-center gap-1 mt-2">
                        <TrendingUp className="h-4 w-4 text-green-600" />
                        <span className="text-sm text-green-600">+15.2%</span>
                      </div>
                    </div>
                    <BarChart3 className="h-8 w-8 text-green-600" />
                  </div>
                </CardContent>
              </Card>

              {/* Meetings Scheduled */}
              <Card>
                <CardContent className="pt-6">
                  <div className="flex items-center justify-between">
                    <div>
                      <p className="text-sm text-gray-600">Meetings</p>
                      <p className="text-2xl font-bold text-gray-900 mt-1">
                        {analytics.meetings_scheduled.toLocaleString()}
                      </p>
                      <div className="flex items-center gap-1 mt-2">
                        <TrendingUp className="h-4 w-4 text-green-600" />
                        <span className="text-sm text-green-600">+22.1%</span>
                      </div>
                    </div>
                    <Calendar className="h-8 w-8 text-orange-600" />
                  </div>
                </CardContent>
              </Card>
            </div>

            {/* Conversion Metrics */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <Card>
                <CardHeader>
                  <CardTitle>Conversion Rate</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-center">
                    <p className="text-4xl font-bold text-blue-600">
                      {analytics.conversion_rate}%
                    </p>
                    <p className="text-sm text-gray-600 mt-2">
                      Emails to Responses
                    </p>
                  </div>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle>Avg Response Time</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-center">
                    <p className="text-4xl font-bold text-purple-600">
                      {analytics.avg_response_time}
                    </p>
                    <p className="text-sm text-gray-600 mt-2">Days</p>
                  </div>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle>Meeting Conversion</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-center">
                    <p className="text-4xl font-bold text-green-600">
                      {((analytics.meetings_scheduled / analytics.responses_received) * 100).toFixed(1)}%
                    </p>
                    <p className="text-sm text-gray-600 mt-2">
                      Responses to Meetings
                    </p>
                  </div>
                </CardContent>
              </Card>
            </div>

            {/* Lead Sources */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <PieChart className="h-5 w-5" />
                  Lead Sources Breakdown
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {analytics.lead_sources.map((source, index) => {
                    const percentage = (source.count / analytics.leads_generated) * 100;
                    const colors = ['bg-blue-600', 'bg-purple-600', 'bg-green-600'];
                    
                    return (
                      <div key={index}>
                        <div className="flex items-center justify-between mb-2">
                          <span className="text-sm font-medium text-gray-700">
                            {source.source}
                          </span>
                          <span className="text-sm text-gray-600">
                            {source.count.toLocaleString()} ({percentage.toFixed(1)}%)
                          </span>
                        </div>
                        <div className="w-full bg-gray-200 rounded-full h-2">
                          <div
                            className={`h-2 rounded-full ${colors[index % colors.length]}`}
                            style={{ width: `${percentage}%` }}
                          ></div>
                        </div>
                      </div>
                    );
                  })}
                </div>
              </CardContent>
            </Card>

            {/* Email Performance Funnel */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <LineChart className="h-5 w-5" />
                  Email Campaign Funnel
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {/* Sent */}
                  <div>
                    <div className="flex items-center justify-between mb-2">
                      <span className="text-sm font-medium text-gray-700">Sent</span>
                      <span className="text-sm text-gray-600">
                        {analytics.email_performance.sent.toLocaleString()} (100%)
                      </span>
                    </div>
                    <div className="w-full bg-gray-200 rounded-full h-3">
                      <div className="bg-blue-600 h-3 rounded-full" style={{ width: '100%' }}></div>
                    </div>
                  </div>

                  {/* Opened */}
                  <div>
                    <div className="flex items-center justify-between mb-2">
                      <span className="text-sm font-medium text-gray-700">Opened</span>
                      <span className="text-sm text-gray-600">
                        {analytics.email_performance.opened.toLocaleString()} (
                        {((analytics.email_performance.opened / analytics.email_performance.sent) * 100).toFixed(1)}%)
                      </span>
                    </div>
                    <div className="w-full bg-gray-200 rounded-full h-3">
                      <div
                        className="bg-purple-600 h-3 rounded-full"
                        style={{
                          width: `${(analytics.email_performance.opened / analytics.email_performance.sent) * 100}%`
                        }}
                      ></div>
                    </div>
                  </div>

                  {/* Clicked */}
                  <div>
                    <div className="flex items-center justify-between mb-2">
                      <span className="text-sm font-medium text-gray-700">Clicked</span>
                      <span className="text-sm text-gray-600">
                        {analytics.email_performance.clicked.toLocaleString()} (
                        {((analytics.email_performance.clicked / analytics.email_performance.sent) * 100).toFixed(1)}%)
                      </span>
                    </div>
                    <div className="w-full bg-gray-200 rounded-full h-3">
                      <div
                        className="bg-green-600 h-3 rounded-full"
                        style={{
                          width: `${(analytics.email_performance.clicked / analytics.email_performance.sent) * 100}%`
                        }}
                      ></div>
                    </div>
                  </div>

                  {/* Replied */}
                  <div>
                    <div className="flex items-center justify-between mb-2">
                      <span className="text-sm font-medium text-gray-700">Replied</span>
                      <span className="text-sm text-gray-600">
                        {analytics.email_performance.replied.toLocaleString()} (
                        {((analytics.email_performance.replied / analytics.email_performance.sent) * 100).toFixed(1)}%)
                      </span>
                    </div>
                    <div className="w-full bg-gray-200 rounded-full h-3">
                      <div
                        className="bg-orange-600 h-3 rounded-full"
                        style={{
                          width: `${(analytics.email_performance.replied / analytics.email_performance.sent) * 100}%`
                        }}
                      ></div>
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>
          </>
        )}

        {/* Error State */}
        {error && !analytics && (
          <Card className="border-red-200 bg-red-50">
            <CardContent className="pt-6">
              <div className="flex items-center gap-3">
                <div className="flex-1">
                  <p className="text-sm font-medium text-red-900">Error loading analytics</p>
                  <p className="text-sm text-red-700">{error}</p>
                </div>
                <Button variant="outline" size="sm" onClick={fetchAnalytics}>
                  Retry
                </Button>
              </div>
            </CardContent>
          </Card>
        )}
      </div>
    </DashboardLayout>
  );
};

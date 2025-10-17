import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/Card';
import { Button } from '../ui/Button';
import {
  AlertTriangle, CheckCircle, XCircle, TrendingUp, 
  RefreshCw, Bell, BellOff, Settings
} from 'lucide-react';

interface APIUsageStat {
  provider: string;
  monthly_limit: number;
  current_usage: number;
  usage_percentage: number;
  status: string;
  remaining: number;
  is_active: boolean;
}

interface APINotification {
  id: number;
  provider: string;
  notification_type: string;
  message: string;
  usage_percentage: number;
  is_read: boolean;
  created_at: string;
}

export function APIUsageDashboard() {
  const [stats, setStats] = useState<APIUsageStat[]>([]);
  const [notifications, setNotifications] = useState<APINotification[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchUsageStats();
    fetchNotifications();
    
    // Refresh every 5 minutes
    const interval = setInterval(() => {
      fetchUsageStats();
      fetchNotifications();
    }, 300000);
    
    return () => clearInterval(interval);
  }, []);

  const fetchUsageStats = async () => {
    try {
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      const response = await fetch('http://localhost:8000/api/v1/super-admin/usage/stats', {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      
      if (response.ok) {
        const data = await response.json();
        setStats(data.stats || []);
      }
    } catch (error) {
      console.error('Error fetching usage stats:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchNotifications = async () => {
    try {
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      const response = await fetch('http://localhost:8000/api/v1/super-admin/usage/notifications', {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      
      if (response.ok) {
        const data = await response.json();
        setNotifications(data.notifications || []);
      }
    } catch (error) {
      console.error('Error fetching notifications:', error);
    }
  };

  const markNotificationRead = async (notificationId: number) => {
    try {
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      const response = await fetch(
        `http://localhost:8000/api/v1/super-admin/usage/notifications/${notificationId}/read`,
        {
          method: 'POST',
          headers: { 'Authorization': `Bearer ${token}` }
        }
      );
      
      if (response.ok) {
        setNotifications(notifications.filter(n => n.id !== notificationId));
      }
    } catch (error) {
      console.error('Error marking notification read:', error);
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'normal': return 'text-green-600 bg-green-100';
      case 'warning': return 'text-yellow-600 bg-yellow-100';
      case 'critical': return 'text-red-600 bg-red-100';
      case 'exceeded': return 'text-red-800 bg-red-200';
      default: return 'text-gray-600 bg-gray-100';
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'normal': return <CheckCircle className="h-5 w-5 text-green-600" />;
      case 'warning': return <AlertTriangle className="h-5 w-5 text-yellow-600" />;
      case 'critical': return <AlertTriangle className="h-5 w-5 text-red-600" />;
      case 'exceeded': return <XCircle className="h-5 w-5 text-red-800" />;
      default: return null;
    }
  };

  const getProviderDisplayName = (provider: string) => {
    const names: Record<string, string> = {
      'apify_google_maps': 'Apify - Google Maps',
      'apify_linkedin': 'Apify - LinkedIn',
      'apify_facebook': 'Apify - Facebook',
      'hunter_io': 'Hunter.io'
    };
    return names[provider] || provider;
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <RefreshCw className="h-8 w-8 animate-spin text-blue-600" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-gray-900">API Usage Monitoring</h2>
          <p className="text-gray-600 mt-1">Track external API usage and quotas</p>
        </div>
        <Button onClick={fetchUsageStats} variant="outline">
          <RefreshCw className="h-4 w-4 mr-2" />
          Refresh
        </Button>
      </div>

      {/* Notifications */}
      {notifications.length > 0 && (
        <Card className="border-yellow-200 bg-yellow-50">
          <CardHeader>
            <CardTitle className="flex items-center text-yellow-800">
              <Bell className="h-5 w-5 mr-2" />
              API Usage Alerts ({notifications.length})
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {notifications.map((notification) => (
                <div
                  key={notification.id}
                  className="flex items-start justify-between p-3 bg-white rounded-lg border border-yellow-200"
                >
                  <div className="flex-1">
                    <p className="font-medium text-gray-900">{notification.message}</p>
                    <p className="text-sm text-gray-600 mt-1">
                      {getProviderDisplayName(notification.provider)} • {new Date(notification.created_at).toLocaleString()}
                    </p>
                  </div>
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={() => markNotificationRead(notification.id)}
                  >
                    <BellOff className="h-4 w-4" />
                  </Button>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}

      {/* Usage Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {stats.map((stat) => (
          <Card key={stat.provider}>
            <CardHeader>
              <div className="flex items-center justify-between">
                <CardTitle className="text-lg">{getProviderDisplayName(stat.provider)}</CardTitle>
                {getStatusIcon(stat.status)}
              </div>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                {/* Usage Bar */}
                <div>
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-sm font-medium text-gray-700">Usage</span>
                    <span className="text-sm font-bold text-gray-900">
                      {stat.usage_percentage.toFixed(1)}%
                    </span>
                  </div>
                  <div className="w-full bg-gray-200 rounded-full h-3">
                    <div
                      className={`h-3 rounded-full transition-all ${
                        stat.usage_percentage >= 100 ? 'bg-red-800' :
                        stat.usage_percentage >= 90 ? 'bg-red-600' :
                        stat.usage_percentage >= 70 ? 'bg-yellow-600' :
                        'bg-green-600'
                      }`}
                      style={{ width: `${Math.min(stat.usage_percentage, 100)}%` }}
                    ></div>
                  </div>
                </div>

                {/* Stats */}
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <p className="text-xs text-gray-600">Current Usage</p>
                    <p className="text-lg font-semibold text-gray-900">
                      {stat.current_usage.toLocaleString()}
                    </p>
                  </div>
                  <div>
                    <p className="text-xs text-gray-600">Monthly Limit</p>
                    <p className="text-lg font-semibold text-gray-900">
                      {stat.monthly_limit.toLocaleString()}
                    </p>
                  </div>
                  <div>
                    <p className="text-xs text-gray-600">Remaining</p>
                    <p className="text-lg font-semibold text-gray-900">
                      {stat.remaining.toLocaleString()}
                    </p>
                  </div>
                  <div>
                    <p className="text-xs text-gray-600">Status</p>
                    <span className={`inline-flex items-center px-2 py-1 rounded-full text-xs font-medium ${getStatusColor(stat.status)}`}>
                      {stat.status.toUpperCase()}
                    </span>
                  </div>
                </div>

                {/* Warning Messages */}
                {stat.usage_percentage >= 90 && (
                  <div className="mt-4 p-3 bg-red-50 border border-red-200 rounded-lg">
                    <p className="text-sm text-red-800 font-medium">
                      ⚠️ Action Required: Upgrade your API plan soon!
                    </p>
                    <p className="text-xs text-red-600 mt-1">
                      You've used {stat.usage_percentage.toFixed(1)}% of your monthly quota.
                    </p>
                  </div>
                )}
                {stat.usage_percentage >= 70 && stat.usage_percentage < 90 && (
                  <div className="mt-4 p-3 bg-yellow-50 border border-yellow-200 rounded-lg">
                    <p className="text-sm text-yellow-800 font-medium">
                      📊 Notice: Approaching quota limit
                    </p>
                    <p className="text-xs text-yellow-600 mt-1">
                      Consider upgrading if usage continues at this rate.
                    </p>
                  </div>
                )}
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Summary Card */}
      <Card>
        <CardHeader>
          <CardTitle>API Keys Configuration</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            <p className="text-sm text-gray-600">
              Current API keys are configured in your environment. To update limits or keys, use the API endpoints or contact support.
            </p>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mt-4">
              {stats.map((stat) => (
                <div key={stat.provider} className="text-center p-3 bg-gray-50 rounded-lg">
                  <p className="text-xs text-gray-600">{getProviderDisplayName(stat.provider)}</p>
                  <p className={`text-sm font-semibold mt-1 ${stat.is_active ? 'text-green-600' : 'text-red-600'}`}>
                    {stat.is_active ? 'Active' : 'Inactive'}
                  </p>
                </div>
              ))}
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}

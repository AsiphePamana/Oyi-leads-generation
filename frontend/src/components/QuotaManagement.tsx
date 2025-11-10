import React, { useEffect, useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from './ui/Card';
import { AlertCircle, TrendingUp, Users, Mail, Target, Database } from 'lucide-react';
import { API_URL } from '../lib/api';

interface OrganizationQuota {
  organization_id: number;
  organization_name: string;
  lead_generation_limit: number;
  leads_generated: number;
  lead_usage_percentage: number;
  email_sending_limit: number;
  emails_sent: number;
  email_usage_percentage: number;
}

export function QuotaManagement() {
  const [quotas, setQuotas] = useState<OrganizationQuota[]>([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState<'all' | 'exceeded'>('all');

  useEffect(() => {
    fetchQuotas();
  }, []);

  const fetchQuotas = async () => {
    try {
      setLoading(true);
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      
      const response = await fetch(`${API_URL}/super-admin/quotas`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });

      if (response.ok) {
        const data = await response.json();
        setQuotas(data.quotas || []);
      }
    } catch (error) {
      console.error('Error fetching quotas:', error);
    } finally {
      setLoading(false);
    }
  };

  const getUsageColor = (percentage: number) => {
    if (percentage >= 90) return 'text-red-600 bg-red-50';
    if (percentage >= 70) return 'text-yellow-600 bg-yellow-50';
    return 'text-green-600 bg-green-50';
  };

  const getProgressColor = (percentage: number) => {
    if (percentage >= 90) return 'bg-red-500';
    if (percentage >= 70) return 'bg-yellow-500';
    return 'bg-green-500';
  };

  const filteredQuotas = filter === 'exceeded' 
    ? quotas.filter(q => q.lead_usage_percentage >= 90 || q.email_usage_percentage >= 90)
    : quotas;

  if (loading) {
    return (
      <Card>
        <CardContent className="p-8">
          <div className="flex items-center justify-center">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
            <span className="ml-3 text-gray-600">Loading quota data...</span>
          </div>
        </CardContent>
      </Card>
    );
  }

  return (
    <div className="space-y-6">
      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600">Total Organizations</p>
                <p className="text-2xl font-bold">{quotas.length}</p>
              </div>
              <Database className="h-8 w-8 text-blue-600" />
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600">High Usage (&gt;70%)</p>
                <p className="text-2xl font-bold text-yellow-600">
                  {quotas.filter(q => q.lead_usage_percentage >= 70 || q.email_usage_percentage >= 70).length}
                </p>
              </div>
              <TrendingUp className="h-8 w-8 text-yellow-600" />
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600">Exceeded (&gt;90%)</p>
                <p className="text-2xl font-bold text-red-600">
                  {quotas.filter(q => q.lead_usage_percentage >= 90 || q.email_usage_percentage >= 90).length}
                </p>
              </div>
              <AlertCircle className="h-8 w-8 text-red-600" />
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600">Total Leads</p>
                <p className="text-2xl font-bold">
                  {quotas.reduce((sum, q) => sum + q.leads_generated, 0)}
                </p>
              </div>
              <Users className="h-8 w-8 text-green-600" />
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Filter Buttons */}
      <div className="flex gap-2">
        <button
          onClick={() => setFilter('all')}
          className={`px-4 py-2 rounded-lg font-medium ${
            filter === 'all'
              ? 'bg-blue-600 text-white'
              : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
          }`}
        >
          All Organizations ({quotas.length})
        </button>
        <button
          onClick={() => setFilter('exceeded')}
          className={`px-4 py-2 rounded-lg font-medium ${
            filter === 'exceeded'
              ? 'bg-red-600 text-white'
              : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
          }`}
        >
          High Usage ({quotas.filter(q => q.lead_usage_percentage >= 90 || q.email_usage_percentage >= 90).length})
        </button>
      </div>

      {/* Quota Table */}
      <Card>
        <CardHeader>
          <CardTitle>Organization Quotas</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b">
                  <th className="text-left p-3 font-medium text-gray-700">Organization</th>
                  <th className="text-left p-3 font-medium text-gray-700">Lead Generation</th>
                  <th className="text-left p-3 font-medium text-gray-700">Email Sending</th>
                  <th className="text-left p-3 font-medium text-gray-700">Status</th>
                </tr>
              </thead>
              <tbody>
                {filteredQuotas.map((quota) => (
                  <tr key={quota.organization_id} className="border-b hover:bg-gray-50">
                    <td className="p-3">
                      <div>
                        <p className="font-medium">{quota.organization_name}</p>
                        <p className="text-sm text-gray-500">ID: {quota.organization_id}</p>
                      </div>
                    </td>
                    <td className="p-3">
                      <div className="space-y-2">
                        <div className="flex items-center justify-between text-sm">
                          <span>{quota.leads_generated} / {quota.lead_generation_limit}</span>
                          <span className={`px-2 py-1 rounded text-xs font-medium ${getUsageColor(quota.lead_usage_percentage)}`}>
                            {quota.lead_usage_percentage.toFixed(1)}%
                          </span>
                        </div>
                        <div className="w-full bg-gray-200 rounded-full h-2">
                          <div
                            className={`h-2 rounded-full ${getProgressColor(quota.lead_usage_percentage)}`}
                            style={{ width: `${Math.min(quota.lead_usage_percentage, 100)}%` }}
                          ></div>
                        </div>
                      </div>
                    </td>
                    <td className="p-3">
                      <div className="space-y-2">
                        <div className="flex items-center justify-between text-sm">
                          <span>{quota.emails_sent} / {quota.email_sending_limit}</span>
                          <span className={`px-2 py-1 rounded text-xs font-medium ${getUsageColor(quota.email_usage_percentage)}`}>
                            {quota.email_usage_percentage.toFixed(1)}%
                          </span>
                        </div>
                        <div className="w-full bg-gray-200 rounded-full h-2">
                          <div
                            className={`h-2 rounded-full ${getProgressColor(quota.email_usage_percentage)}`}
                            style={{ width: `${Math.min(quota.email_usage_percentage, 100)}%` }}
                          ></div>
                        </div>
                      </div>
                    </td>
                    <td className="p-3">
                      {(quota.lead_usage_percentage >= 90 || quota.email_usage_percentage >= 90) ? (
                        <span className="inline-flex items-center px-3 py-1 rounded-full text-xs font-medium bg-red-100 text-red-800">
                          <AlertCircle className="h-3 w-3 mr-1" />
                          Exceeded
                        </span>
                      ) : (quota.lead_usage_percentage >= 70 || quota.email_usage_percentage >= 70) ? (
                        <span className="inline-flex items-center px-3 py-1 rounded-full text-xs font-medium bg-yellow-100 text-yellow-800">
                          <TrendingUp className="h-3 w-3 mr-1" />
                          High Usage
                        </span>
                      ) : (
                        <span className="inline-flex items-center px-3 py-1 rounded-full text-xs font-medium bg-green-100 text-green-800">
                          Normal
                        </span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {filteredQuotas.length === 0 && (
            <div className="text-center py-8 text-gray-500">
              No organizations found matching the filter.
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}

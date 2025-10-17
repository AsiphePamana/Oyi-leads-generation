import React, { useEffect, useState } from 'react';
import { DashboardLayout } from '../components/layout/DashboardLayout';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { Clock, AlertCircle, CheckCircle, Calendar } from 'lucide-react';

interface TrialOrganization {
  id: number;
  name: string;
  trial_start_date: string;
  trial_end_date: string;
  days_remaining: number;
  is_trial_expired: boolean;
  package_name: string;
}

export const TrialManagement: React.FC = () => {
  const [expiringTrials, setExpiringTrials] = useState<TrialOrganization[]>([]);
  const [stats, setStats] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchTrialData();
  }, []);

  const fetchTrialData = async () => {
    try {
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      
      const [expiringResponse, statsResponse] = await Promise.all([
        fetch('http://localhost:8000/api/v1/super-admin/trials/expiring?days=30', {
          headers: { 'Authorization': `Bearer ${token}` }
        }),
        fetch('http://localhost:8000/api/v1/super-admin/trials/stats', {
          headers: { 'Authorization': `Bearer ${token}` }
        })
      ]);

      if (expiringResponse.ok) {
        const data = await expiringResponse.json();
        setExpiringTrials(data.organizations || []);
      }

      if (statsResponse.ok) {
        const data = await statsResponse.json();
        setStats(data);
      }
    } catch (error) {
      console.error('Error fetching trial data:', error);
    } finally {
      setLoading(false);
    }
  };

  const extendTrial = async (orgId: number, days: number) => {
    try {
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      const response = await fetch(`http://localhost:8000/api/v1/super-admin/trials/extend/${orgId}`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ extension_days: days })
      });

      if (response.ok) {
        alert('Trial extended successfully!');
        fetchTrialData();
      }
    } catch (error) {
      console.error('Error extending trial:', error);
    }
  };

  return (
    <DashboardLayout>
      <div className="p-8">
        <div className="mb-6">
          <h1 className="text-3xl font-bold text-gray-900">Trial Management</h1>
          <p className="text-gray-600 mt-1">Monitor and manage organization trial periods</p>
        </div>

        {/* Stats Cards */}
        {stats && (
          <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
            <Card 
              className="cursor-pointer hover:shadow-lg transition-shadow"
              onClick={() => alert(`Active Trials: ${stats.active_trials}\n\nOrganizations currently on active trial periods.\n\nClick to view detailed list of active trials.`)}
            >
              <CardHeader>
                <CardTitle className="text-sm font-medium text-gray-600">Active Trials</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="flex items-center justify-between">
                  <span className="text-3xl font-bold text-gray-900">{stats.active_trials}</span>
                  <CheckCircle className="h-8 w-8 text-green-500" />
                </div>
              </CardContent>
            </Card>

            <Card 
              className="cursor-pointer hover:shadow-lg transition-shadow"
              onClick={() => alert(`Expiring Soon: ${stats.expiring_soon}\n\nTrials expiring in the next 3 days.\n\nThese organizations need immediate attention!`)}
            >
              <CardHeader>
                <CardTitle className="text-sm font-medium text-gray-600">Expiring Soon</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="flex items-center justify-between">
                  <span className="text-3xl font-bold text-orange-600">{stats.expiring_soon}</span>
                  <AlertCircle className="h-8 w-8 text-orange-500" />
                </div>
              </CardContent>
            </Card>

            <Card 
              className="cursor-pointer hover:shadow-lg transition-shadow"
              onClick={() => alert(`Expired Trials: ${stats.expired_trials}\n\nOrganizations with expired trial periods.\n\nFollow up to convert to paid subscriptions!`)}
            >
              <CardHeader>
                <CardTitle className="text-sm font-medium text-gray-600">Expired</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="flex items-center justify-between">
                  <span className="text-3xl font-bold text-red-600">{stats.expired_trials}</span>
                  <Clock className="h-8 w-8 text-red-500" />
                </div>
              </CardContent>
            </Card>

            <Card className="cursor-default">
              <CardHeader>
                <CardTitle className="text-sm font-medium text-gray-600">Conversion Rate</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="flex items-center justify-between">
                  <span className="text-3xl font-bold text-blue-600">{stats.conversion_rate}%</span>
                  <Calendar className="h-8 w-8 text-blue-500" />
                </div>
              </CardContent>
            </Card>
          </div>
        )}

        {/* Expiring Trials Table */}
        <Card>
          <CardHeader>
            <CardTitle>Expiring Trials (Next 30 Days)</CardTitle>
          </CardHeader>
          <CardContent>
            {loading ? (
              <div className="text-center py-12">
                <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary mx-auto"></div>
                <p className="mt-4 text-gray-600">Loading trials...</p>
              </div>
            ) : expiringTrials.length === 0 ? (
              <div className="text-center py-12">
                <Clock className="h-12 w-12 text-gray-400 mx-auto mb-4" />
                <p className="text-gray-600">No trials expiring in the next 30 days</p>
              </div>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full">
                  <thead>
                    <tr className="border-b">
                      <th className="text-left py-3 px-4 font-semibold text-gray-700">Organization</th>
                      <th className="text-left py-3 px-4 font-semibold text-gray-700">Package</th>
                      <th className="text-left py-3 px-4 font-semibold text-gray-700">Start Date</th>
                      <th className="text-left py-3 px-4 font-semibold text-gray-700">End Date</th>
                      <th className="text-left py-3 px-4 font-semibold text-gray-700">Days Left</th>
                      <th className="text-left py-3 px-4 font-semibold text-gray-700">Status</th>
                      <th className="text-right py-3 px-4 font-semibold text-gray-700">Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    {expiringTrials.map((org) => (
                      <tr key={org.id} className="border-b hover:bg-gray-50">
                        <td className="py-3 px-4 font-medium">{org.name}</td>
                        <td className="py-3 px-4">{org.package_name}</td>
                        <td className="py-3 px-4 text-sm text-gray-600">
                          {new Date(org.trial_start_date).toLocaleDateString()}
                        </td>
                        <td className="py-3 px-4 text-sm text-gray-600">
                          {new Date(org.trial_end_date).toLocaleDateString()}
                        </td>
                        <td className="py-3 px-4">
                          <span className={`font-semibold ${
                            org.days_remaining <= 3 ? 'text-red-600' :
                            org.days_remaining <= 7 ? 'text-orange-600' :
                            'text-green-600'
                          }`}>
                            {org.days_remaining} days
                          </span>
                        </td>
                        <td className="py-3 px-4">
                          {org.is_trial_expired ? (
                            <span className="bg-red-100 text-red-800 text-xs px-2 py-1 rounded">
                              Expired
                            </span>
                          ) : org.days_remaining <= 3 ? (
                            <span className="bg-red-100 text-red-800 text-xs px-2 py-1 rounded">
                              Critical
                            </span>
                          ) : org.days_remaining <= 7 ? (
                            <span className="bg-orange-100 text-orange-800 text-xs px-2 py-1 rounded">
                              Warning
                            </span>
                          ) : (
                            <span className="bg-green-100 text-green-800 text-xs px-2 py-1 rounded">
                              Active
                            </span>
                          )}
                        </td>
                        <td className="py-3 px-4 text-right">
                          <div className="flex gap-2 justify-end">
                            <Button
                              size="sm"
                              variant="outline"
                              onClick={() => extendTrial(org.id, 7)}
                            >
                              +7 days
                            </Button>
                            <Button
                              size="sm"
                              variant="outline"
                              onClick={() => extendTrial(org.id, 14)}
                            >
                              +14 days
                            </Button>
                          </div>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </DashboardLayout>
  );
};

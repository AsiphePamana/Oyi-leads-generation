import React, { useEffect, useState } from 'react';
import { DashboardLayout } from '../components/layout/DashboardLayout';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { Clock, AlertCircle, CheckCircle, Calendar, RefreshCw, Search, Download, Eye, X } from 'lucide-react';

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
  const [activeTrials, setActiveTrials] = useState<TrialOrganization[]>([]);
  const [expiredTrials, setExpiredTrials] = useState<TrialOrganization[]>([]);
  const [stats, setStats] = useState<any>(null);
  const [showActiveModal, setShowActiveModal] = useState(false);
  const [showExpiredModal, setShowExpiredModal] = useState(false);
  const [showExpiringModal, setShowExpiringModal] = useState(false);
  const [showConvertedModal, setShowConvertedModal] = useState(false);
  const [showDetailsModal, setShowDetailsModal] = useState(false);
  const [selectedOrg, setSelectedOrg] = useState<TrialOrganization | null>(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [lastUpdated, setLastUpdated] = useState<Date>(new Date());
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchTrialData();
    
    // Auto-refresh every 5 minutes (300 seconds)
    const intervalId = setInterval(() => {
      fetchTrialData();
    }, 300000);
    
    return () => clearInterval(intervalId);
  }, []);

  const fetchTrialData = async () => {
    try {
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      
      if (!token) {
        console.error('No authentication token found');
        setLoading(false);
        return;
      }

      const headers = {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json'
      };
      
      const [expiringResponse, statsResponse, activeResponse, expiredResponse] = await Promise.all([
        fetch('/api/v1/super-admin/trials/expiring?days=30', { headers }),
        fetch('/api/v1/super-admin/trials/stats', { headers }),
        fetch('/api/v1/super-admin/trials/active', { headers }),
        fetch('/api/v1/super-admin/trials/expired', { headers })
      ]);

      // Log responses for debugging
      console.log('API Responses:', {
        expiring: expiringResponse.status,
        stats: statsResponse.status,
        active: activeResponse.status,
        expired: expiredResponse.status
      });

      if (expiringResponse.ok) {
        const data = await expiringResponse.json();
        setExpiringTrials(data.organizations || data.expiring_trials || []);
      } else {
        console.error('Expiring trials error:', expiringResponse.status, await expiringResponse.text());
      }

      if (statsResponse.ok) {
        const data = await statsResponse.json();
        setStats(data);
      } else {
        console.error('Stats error:', statsResponse.status, await statsResponse.text());
      }

      if (activeResponse.ok) {
        const data = await activeResponse.json();
        setActiveTrials(data.organizations || []);
      } else {
        console.error('Active trials error:', activeResponse.status, await activeResponse.text());
      }

      if (expiredResponse.ok) {
        const data = await expiredResponse.json();
        setExpiredTrials(data.organizations || []);
      } else {
        console.error('Expired trials error:', expiredResponse.status, await expiredResponse.text());
      }

      setLastUpdated(new Date());
    } catch (error) {
      console.error('Error fetching trial data:', error);
    } finally {
      setLoading(false);
    }
  };

  const getTimeSinceUpdate = () => {
    const seconds = Math.floor((Date.now() - lastUpdated.getTime()) / 1000);
    if (seconds < 60) return `${seconds}s ago`;
    const minutes = Math.floor(seconds / 60);
    if (minutes < 60) return `${minutes}m ago`;
    const hours = Math.floor(minutes / 60);
    return `${hours}h ago`;
  };

  const filterTrials = (trials: TrialOrganization[]) => {
    if (!searchTerm) return trials;
    return trials.filter(org => 
      org.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
      org.package_name.toLowerCase().includes(searchTerm.toLowerCase())
    );
  };

  const exportToCSV = (data: TrialOrganization[], filename: string) => {
    const headers = ['Organization', 'Package', 'Trial Start', 'Trial End', 'Days Remaining', 'Status'];
    const rows = data.map(org => [
      org.name,
      org.package_name,
      org.trial_start_date,
      org.trial_end_date,
      org.days_remaining.toString(),
      org.is_trial_expired ? 'Expired' : 'Active'
    ]);

    const csvContent = [
      headers.join(','),
      ...rows.map(row => row.map(cell => `"${cell}"`).join(','))
    ].join('\n');

    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement('a');
    const url = URL.createObjectURL(blob);
    link.setAttribute('href', url);
    link.setAttribute('download', `${filename}_${new Date().toISOString().split('T')[0]}.csv`);
    link.style.visibility = 'hidden';
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  const viewDetails = (org: TrialOrganization) => {
    setSelectedOrg(org);
    setShowDetailsModal(true);
  };

  const extendTrial = async (orgId: number, days: number) => {
    try {
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      const response = await fetch(`/api/v1/super-admin/trials/extend/${orgId}`, {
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
              onClick={() => setShowExpiringModal(true)}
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

            <Card 
              className="cursor-pointer hover:shadow-lg transition-shadow"
              onClick={() => setShowConvertedModal(true)}
            >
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

        {/* Expiring Soon Modal */}
        {showExpiringModal && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
            <div className="bg-white rounded-lg max-w-6xl w-full max-h-[85vh] overflow-hidden">
              <div className="p-6 border-b">
                <div className="flex justify-between items-center mb-4">
                  <h2 className="text-2xl font-bold text-gray-900">
                    Expiring Soon ({filterTrials(expiringTrials).length})
                  </h2>
                  <button 
                    onClick={() => { setShowExpiringModal(false); setSearchTerm(''); }}
                    className="text-gray-400 hover:text-gray-600"
                  >
                    <X className="h-6 w-6" />
                  </button>
                </div>
                <div className="flex gap-3">
                  <div className="flex-1 relative">
                    <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
                    <input
                      type="text"
                      placeholder="Search organizations or packages..."
                      value={searchTerm}
                      onChange={(e) => setSearchTerm(e.target.value)}
                      className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    />
                  </div>
                  <Button
                    variant="outline"
                    onClick={() => exportToCSV(filterTrials(expiringTrials), 'expiring_soon_trials')}
                  >
                    <Download className="h-4 w-4 mr-2" />
                    Export CSV
                  </Button>
                </div>
              </div>
              <div className="p-6 overflow-y-auto max-h-[60vh]">
                {filterTrials(expiringTrials).length === 0 ? (
                  <p className="text-gray-500 text-center py-8">
                    {searchTerm ? 'No trials match your search' : 'No trials expiring in the next 30 days'}
                  </p>
                ) : (
                  <table className="min-w-full">
                    <thead>
                      <tr className="border-b">
                        <th className="py-3 px-4 text-left text-sm font-semibold text-gray-700">Organization</th>
                        <th className="py-3 px-4 text-left text-sm font-semibold text-gray-700">Package</th>
                        <th className="py-3 px-4 text-left text-sm font-semibold text-gray-700">Expires On</th>
                        <th className="py-3 px-4 text-left text-sm font-semibold text-gray-700">Days Until Expiry</th>
                        <th className="py-3 px-4 text-right text-sm font-semibold text-gray-700">Actions</th>
                      </tr>
                    </thead>
                    <tbody>
                      {filterTrials(expiringTrials).map((org) => (
                        <tr key={org.id} className="border-b hover:bg-gray-50">
                          <td className="py-3 px-4 font-medium text-gray-900">{org.name}</td>
                          <td className="py-3 px-4 text-gray-600">{org.package_name}</td>
                          <td className="py-3 px-4 text-gray-600">
                            {new Date(org.trial_end_date).toLocaleDateString()}
                          </td>
                          <td className="py-3 px-4">
                            <span className={`font-semibold ${
                              org.days_remaining <= 3 ? 'text-red-600' :
                              org.days_remaining <= 7 ? 'text-orange-600' :
                              'text-yellow-600'
                            }`}>
                              {org.days_remaining} days
                            </span>
                          </td>
                          <td className="py-3 px-4 text-right">
                            <div className="flex gap-2 justify-end">
                              <Button 
                                size="sm" 
                                variant="outline" 
                                onClick={() => viewDetails(org)}
                              >
                                <Eye className="h-4 w-4 mr-1" />
                                View
                              </Button>
                              <Button 
                                size="sm" 
                                onClick={() => { extendTrial(org.id, 7); setShowExpiringModal(false); }}
                              >
                                +7 days
                              </Button>
                              <Button 
                                size="sm"
                                onClick={() => { extendTrial(org.id, 14); setShowExpiringModal(false); }}
                              >
                                +14 days
                              </Button>
                            </div>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                )}
              </div>
            </div>
          </div>
        )}

        {/* Converted Users Modal */}
        {showConvertedModal && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
            <div className="bg-white rounded-lg max-w-5xl w-full max-h-[85vh] overflow-hidden">
              <div className="p-6 border-b">
                <div className="flex justify-between items-center">
                  <div>
                    <h2 className="text-2xl font-bold text-gray-900">
                      Converted Users ({stats?.total_conversions || 0})
                    </h2>
                    <p className="text-sm text-gray-600 mt-1">
                      Organizations that upgraded from trial to paid packages
                    </p>
                  </div>
                  <button 
                    onClick={() => setShowConvertedModal(false)}
                    className="text-gray-400 hover:text-gray-600"
                  >
                    <X className="h-6 w-6" />
                  </button>
                </div>
              </div>
              <div className="p-6 overflow-y-auto max-h-[60vh]">
                <div className="bg-blue-50 border border-blue-200 rounded-lg p-6 text-center">
                  <Calendar className="h-12 w-12 text-blue-500 mx-auto mb-3" />
                  <h3 className="text-lg font-semibold text-gray-900 mb-2">
                    Conversion Rate: {stats?.conversion_rate || 0}%
                  </h3>
                  <p className="text-gray-600 mb-4">
                    {stats?.total_conversions || 0} organizations have successfully converted from trial to paid plans
                  </p>
                  <div className="text-sm text-gray-500">
                    <p>💡 <strong>Tip:</strong> Organizations that had trial periods and are now on paid packages are considered "converted"</p>
                    <p className="mt-2">This includes organizations with active paid subscriptions who previously had trial periods</p>
                  </div>
                </div>
                
                <div className="mt-6 bg-gray-50 border border-gray-200 rounded-lg p-4">
                  <h4 className="font-semibold text-gray-700 mb-2">Conversion Insights:</h4>
                  <ul className="space-y-2 text-sm text-gray-600">
                    <li>• Total trials started: Tracking organizations with trial periods</li>
                    <li>• Successful conversions: {stats?.total_conversions || 0} organizations</li>
                    <li>• Conversion rate: {stats?.conversion_rate || 0}%</li>
                  </ul>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Organization Details Modal */}
        {showDetailsModal && selectedOrg && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
            <div className="bg-white rounded-lg max-w-3xl w-full max-h-[85vh] overflow-hidden">
              <div className="p-6 border-b flex justify-between items-center">
                <div>
                  <h2 className="text-2xl font-bold text-gray-900">{selectedOrg.name}</h2>
                  <p className="text-sm text-gray-600 mt-1">Organization Details</p>
                </div>
                <button 
                  onClick={() => { setShowDetailsModal(false); setSelectedOrg(null); }}
                  className="text-gray-400 hover:text-gray-600"
                >
                  <X className="h-6 w-6" />
                </button>
              </div>
              <div className="p-6 overflow-y-auto max-h-[60vh]">
                <div className="space-y-6">
                  {/* Trial Information */}
                  <div>
                    <h3 className="font-semibold text-gray-700 mb-3 flex items-center">
                      <Clock className="h-5 w-5 mr-2" />
                      Trial Information
                    </h3>
                    <div className="grid grid-cols-2 gap-4 bg-gray-50 p-4 rounded-lg">
                      <div>
                        <p className="text-sm text-gray-500">Trial Start</p>
                        <p className="font-medium text-gray-900">
                          {new Date(selectedOrg.trial_start_date).toLocaleDateString()}
                        </p>
                      </div>
                      <div>
                        <p className="text-sm text-gray-500">Trial End</p>
                        <p className="font-medium text-gray-900">
                          {new Date(selectedOrg.trial_end_date).toLocaleDateString()}
                        </p>
                      </div>
                      <div>
                        <p className="text-sm text-gray-500">Days Remaining</p>
                        <p className={`font-bold text-lg ${
                          selectedOrg.days_remaining <= 3 ? 'text-red-600' :
                          selectedOrg.days_remaining <= 7 ? 'text-orange-600' :
                          'text-green-600'
                        }`}>
                          {selectedOrg.days_remaining} days
                        </p>
                      </div>
                      <div>
                        <p className="text-sm text-gray-500">Package</p>
                        <p className="font-medium text-gray-900">{selectedOrg.package_name}</p>
                      </div>
                      <div className="col-span-2">
                        <p className="text-sm text-gray-500">Status</p>
                        <span className={`inline-flex items-center px-3 py-1 rounded-full text-sm font-semibold ${
                          selectedOrg.is_trial_expired 
                            ? 'bg-red-100 text-red-800' 
                            : selectedOrg.days_remaining <= 3
                            ? 'bg-red-100 text-red-800'
                            : selectedOrg.days_remaining <= 7
                            ? 'bg-orange-100 text-orange-800'
                            : 'bg-green-100 text-green-800'
                        }`}>
                          {selectedOrg.is_trial_expired ? '❌ Expired' :
                           selectedOrg.days_remaining <= 3 ? '🔴 Critical' :
                           selectedOrg.days_remaining <= 7 ? '🟠 Warning' :
                           '✅ Active'}
                        </span>
                      </div>
                    </div>
                  </div>
                  
                  {/* Quick Actions */}
                  <div className="border-t pt-4">
                    <h3 className="font-semibold text-gray-700 mb-3">Quick Actions</h3>
                    <div className="flex flex-wrap gap-3">
                      <Button 
                        onClick={() => { 
                          extendTrial(selectedOrg.id, 7); 
                          setShowDetailsModal(false); 
                        }}
                        className="flex-1"
                      >
                        <Clock className="h-4 w-4 mr-2" />
                        Extend Trial (7 days)
                      </Button>
                      <Button 
                        onClick={() => { 
                          extendTrial(selectedOrg.id, 14); 
                          setShowDetailsModal(false); 
                        }}
                        className="flex-1"
                      >
                        <Clock className="h-4 w-4 mr-2" />
                        Extend Trial (14 days)
                      </Button>
                    </div>
                    <Button 
                      variant="outline" 
                      className="w-full mt-3"
                      onClick={() => window.open(`mailto:?subject=Trial Extension for ${selectedOrg.name}`, '_blank')}
                    >
                      📧 Contact Organization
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

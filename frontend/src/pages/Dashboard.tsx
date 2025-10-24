import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { DashboardLayout } from '../components/layout/DashboardLayout';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { useAuth } from '../contexts/AuthContext';
import { usersAPI, organizationsAPI, Organization } from '../lib/api';
import { leadApi, LeadStats, Lead } from '../services/leadApi';
import { Building2, Users, Mail, UserPlus, TrendingUp, Target, Star, DollarSign, RefreshCw } from 'lucide-react';

interface DashboardStats {
  organizationCount: number;
  teamCount: number;
  organizations: Organization[];
  leadStats: LeadStats | null;
  recentLeads: Lead[];
}

export const Dashboard: React.FC = () => {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [stats, setStats] = useState<DashboardStats>({
    organizationCount: 0,
    teamCount: 0,
    organizations: [],
    leadStats: null,
    recentLeads: []
  });
  const [loading, setLoading] = useState(true);
  const [activeOrganization, setActiveOrganization] = useState<Organization | null>(null);
  const [lastUpdated, setLastUpdated] = useState<Date>(new Date());
  const [isPolling, setIsPolling] = useState(false);

  // Redirect Super Admins to Super Admin Dashboard
  useEffect(() => {
    if (user && user.role === 'super_admin') {
      navigate('/super-admin/dashboard', { replace: true });
    }
  }, [user, navigate]);

  const fetchDashboardData = async (silent = false) => {
    // Check if user is authenticated
    const token = localStorage.getItem('access_token') || localStorage.getItem('token');
    if (!token) {
      console.log('No token found, skipping dashboard data fetch');
      if (!silent) setLoading(false);
      return;
    }

    try {
      if (!silent) setLoading(true);
      setIsPolling(true);
      const [profileResponse, orgsResponse, leadStatsResponse, recentLeadsResponse] = await Promise.all([
        usersAPI.getProfile(),
        organizationsAPI.list(),
        leadApi.getLeadStats().catch(() => ({ data: null })),
        leadApi.getLeads({ limit: 5, sort_by: 'created_at', sort_order: 'desc' }).catch(() => ({ data: { leads: [] } }))
      ]);

      const profile = profileResponse.data;
      const organizations = orgsResponse.data;
      const leadStats = leadStatsResponse.data;
      const recentLeads = recentLeadsResponse.data.leads || [];

      setStats({
        organizationCount: profile.organization_count || 0,
        teamCount: profile.team_count || 0,
        organizations,
        leadStats,
        recentLeads
      });
      setLastUpdated(new Date());
      
      // Set active organization to first one
      if (organizations && organizations.length > 0) {
        setActiveOrganization(organizations[0]);
      }
    } catch (error) {
      console.error('Failed to fetch dashboard data:', error);
    } finally {
      if (!silent) setLoading(false);
      setIsPolling(false);
    }
  };

  useEffect(() => {
    fetchDashboardData();
  }, []);

  // Polling logic - Dashboard updates every 30 seconds
  useEffect(() => {
    const intervalId = setInterval(() => {
      fetchDashboardData(true); // Silent polling
    }, 30000); // 30 seconds
    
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
  }, []);

  if (loading) {
    return (
      <DashboardLayout>
        <div className="flex items-center justify-center h-64">
          <div className="text-center">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary mx-auto"></div>
            <p className="mt-4 text-gray-600">Loading dashboard...</p>
          </div>
        </div>
      </DashboardLayout>
    );
  }

  return (
    <DashboardLayout>
      <div className="space-y-8">
        {/* Welcome Section with Upgrade Button */}
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">
              Welcome back, {user?.first_name || 'User'}!
            </h1>
            <p className="mt-2 text-gray-600">
              Here's what's happening with your lead generation activities.
            </p>
          </div>
          <div className="flex gap-3 items-center">
            {/* Last Updated Indicator */}
            <div className="flex items-center gap-2 px-3 py-1.5 rounded-full text-sm bg-blue-50 text-blue-700 mr-2">
              <RefreshCw className={`h-3.5 w-3.5 ${isPolling ? 'animate-spin' : ''}`} />
              <span className="text-xs">
                Updated {Math.floor((Date.now() - lastUpdated.getTime()) / 1000)}s ago
              </span>
            </div>
            <Button 
              variant="outline"
              size="sm"
              onClick={() => fetchDashboardData()}
              disabled={isPolling}
            >
              <RefreshCw className={`h-4 w-4 mr-2 ${isPolling ? 'animate-spin' : ''}`} />
              Refresh
            </Button>
            <Button 
              variant="outline"
              onClick={() => window.location.href = 'mailto:sales@sics.co.za'}
              className="flex items-center gap-2"
            >
              <Mail className="h-4 w-4" />
              Contact Sales
            </Button>
            <Button 
              onClick={() => navigate('/packages')}
              className="bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-700 hover:to-purple-700 text-white flex items-center gap-2 shadow-lg hover:shadow-xl transition-all"
            >
              <TrendingUp className="h-4 w-4" />
              Upgrade Plan
            </Button>
          </div>
        </div>

        {/* Active Organization Banner */}
        {activeOrganization && (
          <div className="bg-gradient-to-r from-indigo-50 to-purple-50 border border-indigo-200 rounded-lg p-4">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <Building2 className="h-6 w-6 text-indigo-600" />
                <div>
                  <p className="text-sm text-gray-600">Active Organization</p>
                  <div className="flex items-center gap-3">
                    <p className="text-lg font-semibold text-gray-900">{activeOrganization.name}</p>
                    {activeOrganization.is_trial && activeOrganization.trial_days_remaining !== undefined && (
                      <span className={`px-3 py-1 rounded-full text-sm font-semibold ${
                        activeOrganization.trial_days_remaining <= 3 ? 'bg-red-100 text-red-700' :
                        activeOrganization.trial_days_remaining <= 7 ? 'bg-orange-100 text-orange-700' :
                        'bg-blue-100 text-blue-700'
                      }`}>
                        🎁 Free Trial: {activeOrganization.trial_days_remaining} {activeOrganization.trial_days_remaining === 1 ? 'day' : 'days'} left
                      </span>
                    )}
                  </div>
                </div>
              </div>
              {stats.organizations.length > 1 && (
                <div className="flex items-center gap-2">
                  <select 
                    value={activeOrganization.id} 
                    onChange={(e) => {
                      const org = stats.organizations.find(o => o.id === Number(e.target.value));
                      if (org) setActiveOrganization(org);
                    }}
                    className="px-4 py-2 border border-gray-300 rounded-lg bg-white text-sm font-medium text-gray-700 hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-blue-500"
                  >
                    {stats.organizations.map(org => (
                      <option key={org.id} value={org.id}>{org.name}</option>
                    ))}
                  </select>
                  <Button 
                    variant="outline" 
                    size="sm"
                    onClick={() => navigate('/organizations')}
                  >
                    Manage
                  </Button>
                </div>
              )}
              {stats.organizations.length === 1 && (
                <Button 
                  variant="outline" 
                  size="sm"
                  onClick={() => navigate('/organizations')}
                >
                  Manage Organization
                </Button>
              )}
            </div>
          </div>
        )}

        {/* Lead Stats Cards */}
        {stats.leadStats && (
          <div>
            <h2 className="text-2xl font-bold text-gray-900 mb-4">Lead Statistics</h2>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
              <Card className="cursor-pointer bg-gradient-cyan text-white border-none shadow-xl hover:shadow-2xl transition-all hover:scale-105" onClick={() => navigate('/leads')}>
                <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                  <CardTitle className="text-sm font-medium text-white/90">Total Leads</CardTitle>
                  <Target className="h-5 w-5 text-white/80" />
                </CardHeader>
                <CardContent>
                  <div className="text-4xl font-bold text-white">{stats.leadStats.total_leads}</div>
                  <p className="text-xs text-white/80 mt-1">
                    {stats.leadStats.leads_this_month} added this month
                  </p>
                </CardContent>
              </Card>

              <Card className="cursor-pointer bg-gradient-blue text-white border-none shadow-xl hover:shadow-2xl transition-all hover:scale-105" onClick={() => navigate('/leads?status=new')}>
                <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                  <CardTitle className="text-sm font-medium text-white/90">New Leads</CardTitle>
                  <TrendingUp className="h-5 w-5 text-white/80" />
                </CardHeader>
                <CardContent>
                  <div className="text-4xl font-bold text-white">{stats.leadStats.new_leads}</div>
                  <p className="text-xs text-white/80 mt-1">
                    Awaiting first contact
                  </p>
                </CardContent>
              </Card>

              <Card className="cursor-pointer bg-gradient-orange text-white border-none shadow-xl hover:shadow-2xl transition-all hover:scale-105" onClick={() => navigate('/leads?priority=high')}>
                <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                  <CardTitle className="text-sm font-medium text-white/90">Hot Leads</CardTitle>
                  <Star className="h-5 w-5 text-white/80" />
                </CardHeader>
                <CardContent>
                  <div className="text-4xl font-bold text-white">{stats.leadStats.hot_leads}</div>
                  <p className="text-xs text-white/80 mt-1">
                    High priority or score ≥80
                  </p>
                </CardContent>
              </Card>

              <Card className="cursor-pointer bg-gradient-purple text-white border-none shadow-xl hover:shadow-2xl transition-all hover:scale-105" onClick={() => navigate('/leads?status=qualified')}>
                <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                  <CardTitle className="text-sm font-medium text-white/90">Conversion Rate</CardTitle>
                  <DollarSign className="h-5 w-5 text-white/80" />
                </CardHeader>
                <CardContent>
                  <div className="text-4xl font-bold text-white">
                    {stats.leadStats.conversion_rate.toFixed(1)}%
                  </div>
                  <p className="text-xs text-white/80 mt-1">
                    Qualified: {stats.leadStats.qualified_leads}
                  </p>
                </CardContent>
              </Card>
            </div>
          </div>
        )}

        {/* Organization Stats Cards */}
        <div>
          <h2 className="text-2xl font-bold text-gray-900 mb-4">Account Overview</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          <Card className="cursor-pointer hover:shadow-lg transition-shadow" onClick={() => navigate('/organizations')}>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Organizations</CardTitle>
              <Building2 className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{stats.organizationCount}</div>
              <p className="text-xs text-muted-foreground">
                Organizations you're part of
              </p>
            </CardContent>
          </Card>

          <Card className="cursor-pointer hover:shadow-lg transition-shadow" onClick={() => navigate('/team')}>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Teams</CardTitle>
              <Users className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{stats.teamCount}</div>
              <p className="text-xs text-muted-foreground">
                Teams you're a member of
              </p>
            </CardContent>
          </Card>

          <Card className="cursor-pointer hover:shadow-lg transition-shadow" onClick={() => navigate('/settings')}>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Email Status</CardTitle>
              <Mail className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {user?.is_active ? '✓' : '!'}
              </div>
              <p className="text-xs text-muted-foreground">
                {user?.is_active ? 'Active' : 'Inactive'}
              </p>
            </CardContent>
          </Card>

          <Card className="cursor-pointer hover:shadow-lg transition-shadow" onClick={() => navigate('/settings')}>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Role</CardTitle>
              <UserPlus className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold capitalize">{user?.role}</div>
              <p className="text-xs text-muted-foreground">
                Your current role
              </p>
            </CardContent>
          </Card>
          </div>
        </div>

        {/* Recent Leads */}
        {stats.recentLeads.length > 0 && (
          <div>
            <div className="flex items-center justify-between mb-6">
              <h2 className="text-2xl font-bold text-gray-900">Recent Leads</h2>
              <Button variant="outline" onClick={() => navigate('/leads')}>
                View All Leads
              </Button>
            </div>
            <Card>
              <div className="overflow-x-auto">
                <table className="w-full">
                  <thead className="bg-gray-50 border-b">
                    <tr>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Name</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Company</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Status</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Score</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Created</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-gray-200">
                    {stats.recentLeads.map((lead) => (
                      <tr key={lead.id} className="hover:bg-gray-50 cursor-pointer" onClick={() => navigate(`/leads/${lead.id}`)}>
                        <td className="px-6 py-4 whitespace-nowrap">
                          <div className="text-sm font-medium text-gray-900">
                            {lead.first_name} {lead.last_name}
                          </div>
                          <div className="text-sm text-gray-500">{lead.email}</div>
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                          {lead.company || '-'}
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap">
                          <span className="px-2 py-1 text-xs font-semibold rounded-full bg-indigo-100 text-indigo-800 capitalize">
                            {lead.status}
                          </span>
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap">
                          <div className="flex items-center">
                            <span className="text-sm font-medium mr-2">{lead.lead_score}</span>
                            <div className="w-16 bg-gray-200 rounded-full h-2">
                              <div className="bg-gradient-to-r from-indigo-600 to-purple-600 h-2 rounded-full" style={{ width: `${lead.lead_score}%` }}></div>
                            </div>
                          </div>
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                          {new Date(lead.created_at).toLocaleDateString()}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </Card>
          </div>
        )}

        {/* Organizations Section */}
        <div>
          <div className="flex items-center justify-between mb-6">
            <h2 className="text-2xl font-bold text-gray-900">Your Organizations</h2>
            <Button onClick={() => navigate('/organizations')}>Create Organization</Button>
          </div>

          {stats.organizations.length === 0 ? (
            <Card>
              <CardContent className="flex flex-col items-center justify-center py-12">
                <Building2 className="h-12 w-12 text-gray-400 mb-4" />
                <h3 className="text-lg font-medium text-gray-900 mb-2">No organizations yet</h3>
                <p className="text-gray-600 text-center mb-4">
                  Create your first organization to start managing leads and teams.
                </p>
                <Button onClick={() => navigate('/organizations')}>Create Your First Organization</Button>
              </CardContent>
            </Card>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {stats.organizations.map((org) => (
                <Card key={org.id} className="hover:shadow-md transition-shadow">
                  <CardHeader>
                    <CardTitle className="flex items-center">
                      <Building2 className="h-5 w-5 mr-2" />
                      {org.name}
                    </CardTitle>
                    {org.description && (
                      <CardDescription>{org.description}</CardDescription>
                    )}
                  </CardHeader>
                  <CardContent>
                    <div className="flex justify-between text-sm text-gray-600">
                      <span>{org.member_count || 0} members</span>
                      <span>{org.team_count || 0} teams</span>
                    </div>
                    <div className="mt-4 flex space-x-2">
                      <Button variant="outline" size="sm" className="flex-1" onClick={(e) => { e.stopPropagation(); navigate('/organizations'); }}>
                        View Details
                      </Button>
                      <Button variant="outline" size="sm" onClick={(e) => { e.stopPropagation(); navigate('/team'); }}>
                        Invite
                      </Button>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          )}
        </div>

        {/* Admin-Only Team Management Section */}
        {user?.role === 'admin' && (
          <div>
            <div className="flex items-center justify-between mb-6">
              <h2 className="text-2xl font-bold text-gray-900">Team Management</h2>
              <Button onClick={() => navigate('/team/invite')}>
                <UserPlus className="h-4 w-4 mr-2" />
                Invite Team Member
              </Button>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              <Card className="bg-gradient-to-br from-indigo-50 to-purple-100 border-indigo-200">
                <CardHeader>
                  <CardTitle className="flex items-center text-indigo-900">
                    <Users className="h-5 w-5 mr-2" />
                    Team Members
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-3xl font-bold text-indigo-900">{stats.teamCount}</div>
                  <p className="text-sm text-indigo-700 mt-2">Active team members</p>
                  <Button variant="outline" size="sm" className="mt-4 w-full" onClick={() => navigate('/team')}>
                    Manage Team
                  </Button>
                </CardContent>
              </Card>

              <Card className="bg-gradient-to-br from-green-50 to-green-100 border-green-200">
                <CardHeader>
                  <CardTitle className="flex items-center text-green-900">
                    <Building2 className="h-5 w-5 mr-2" />
                    Organizations
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-3xl font-bold text-green-900">{stats.organizationCount}</div>
                  <p className="text-sm text-green-700 mt-2">Organizations managed</p>
                  <Button variant="outline" size="sm" className="mt-4 w-full" onClick={() => navigate('/organizations')}>
                    View Organizations
                  </Button>
                </CardContent>
              </Card>

              <Card className="bg-gradient-to-br from-purple-50 to-purple-100 border-purple-200">
                <CardHeader>
                  <CardTitle className="flex items-center text-purple-900">
                    <UserPlus className="h-5 w-5 mr-2" />
                    Package Info
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-lg font-bold text-purple-900">Check Limits</div>
                  <p className="text-sm text-purple-700 mt-2">View team member limits</p>
                  <Button variant="outline" size="sm" className="mt-4 w-full" onClick={() => navigate('/team/stats')}>
                    View Package
                  </Button>
                </CardContent>
              </Card>
            </div>
          </div>
        )}

        {/* Quick Actions */}
        <div>
          <h2 className="text-2xl font-bold text-gray-900 mb-6">Quick Actions</h2>
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <Button variant="outline" className="h-20 flex flex-col" onClick={() => navigate('/leads/new')}>
              <Target className="h-6 w-6 mb-2" />
              Add New Lead
            </Button>
            <Button variant="outline" className="h-20 flex flex-col" onClick={() => navigate('/leads')}>
              <TrendingUp className="h-6 w-6 mb-2" />
              Import Leads
            </Button>
            <Button variant="outline" className="h-20 flex flex-col" onClick={() => navigate('/campaigns')}>
              <Mail className="h-6 w-6 mb-2" />
              Send Campaign
            </Button>
            {user?.role === 'admin' ? (
              <Button variant="outline" className="h-20 flex flex-col" onClick={() => navigate('/team/invite')}>
                <UserPlus className="h-6 w-6 mb-2" />
                Invite Team Member
              </Button>
            ) : (
              <Button variant="outline" className="h-20 flex flex-col" onClick={() => navigate('/organizations')}>
                <Building2 className="h-6 w-6 mb-2" />
                Create Organization
              </Button>
            )}
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
};

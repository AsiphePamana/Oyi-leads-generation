import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { DashboardLayout } from '../components/layout/DashboardLayout';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { useAuth } from '../contexts/AuthContext';
import { usersAPI, organizationsAPI, Organization } from '../lib/api';
import { leadApi, LeadStats, Lead } from '../services/leadApi';
import { Building2, Users, Mail, UserPlus, TrendingUp, Target, Star, DollarSign } from 'lucide-react';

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

  useEffect(() => {
    const fetchDashboardData = async () => {
      // Check if user is authenticated
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      if (!token) {
        console.log('No token found, skipping dashboard data fetch');
        setLoading(false);
        return;
      }

      try {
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
      } catch (error) {
        console.error('Failed to fetch dashboard data:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchDashboardData();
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
        {/* Welcome Section */}
        <div>
          <h1 className="text-3xl font-bold text-gray-900">
            Welcome back, {user?.first_name || 'User'}!
          </h1>
          <p className="mt-2 text-gray-600">
            Here's what's happening with your lead generation activities.
          </p>
        </div>

        {/* Lead Stats Cards */}
        {stats.leadStats && (
          <div>
            <h2 className="text-2xl font-bold text-gray-900 mb-4">Lead Statistics</h2>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
              <Card>
                <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                  <CardTitle className="text-sm font-medium">Total Leads</CardTitle>
                  <Target className="h-4 w-4 text-muted-foreground" />
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold">{stats.leadStats.total_leads}</div>
                  <p className="text-xs text-muted-foreground">
                    {stats.leadStats.leads_this_month} added this month
                  </p>
                </CardContent>
              </Card>

              <Card>
                <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                  <CardTitle className="text-sm font-medium">New Leads</CardTitle>
                  <TrendingUp className="h-4 w-4 text-blue-600" />
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold text-blue-600">{stats.leadStats.new_leads}</div>
                  <p className="text-xs text-muted-foreground">
                    Awaiting first contact
                  </p>
                </CardContent>
              </Card>

              <Card>
                <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                  <CardTitle className="text-sm font-medium">Hot Leads</CardTitle>
                  <Star className="h-4 w-4 text-orange-600" />
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold text-orange-600">{stats.leadStats.hot_leads}</div>
                  <p className="text-xs text-muted-foreground">
                    High priority or score ≥80
                  </p>
                </CardContent>
              </Card>

              <Card>
                <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                  <CardTitle className="text-sm font-medium">Conversion Rate</CardTitle>
                  <DollarSign className="h-4 w-4 text-green-600" />
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold text-green-600">
                    {stats.leadStats.conversion_rate.toFixed(1)}%
                  </div>
                  <p className="text-xs text-muted-foreground">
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
          <Card>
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

          <Card>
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

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Email Status</CardTitle>
              <Mail className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {user?.is_email_verified ? '✓' : '!'}
              </div>
              <p className="text-xs text-muted-foreground">
                {user?.is_email_verified ? 'Verified' : 'Not verified'}
              </p>
            </CardContent>
          </Card>

          <Card>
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
                          <span className="px-2 py-1 text-xs font-semibold rounded-full bg-blue-100 text-blue-800 capitalize">
                            {lead.status}
                          </span>
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap">
                          <div className="flex items-center">
                            <span className="text-sm font-medium mr-2">{lead.lead_score}</span>
                            <div className="w-16 bg-gray-200 rounded-full h-2">
                              <div className="bg-blue-600 h-2 rounded-full" style={{ width: `${lead.lead_score}%` }}></div>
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
            <Button>Create Organization</Button>
          </div>

          {stats.organizations.length === 0 ? (
            <Card>
              <CardContent className="flex flex-col items-center justify-center py-12">
                <Building2 className="h-12 w-12 text-gray-400 mb-4" />
                <h3 className="text-lg font-medium text-gray-900 mb-2">No organizations yet</h3>
                <p className="text-gray-600 text-center mb-4">
                  Create your first organization to start managing leads and teams.
                </p>
                <Button>Create Your First Organization</Button>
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
                      <Button variant="outline" size="sm" className="flex-1">
                        View Details
                      </Button>
                      <Button variant="outline" size="sm">
                        Invite
                      </Button>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          )}
        </div>

        {/* Quick Actions */}
        <div>
          <h2 className="text-2xl font-bold text-gray-900 mb-6">Quick Actions</h2>
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <Button variant="outline" className="h-20 flex flex-col" onClick={() => navigate('/leads/new')}>
              <Target className="h-6 w-6 mb-2" />
              Add New Lead
            </Button>
            <Button variant="outline" className="h-20 flex flex-col" onClick={() => navigate('/import-leads')}>
              <TrendingUp className="h-6 w-6 mb-2" />
              Import Leads
            </Button>
            <Button variant="outline" className="h-20 flex flex-col">
              <Mail className="h-6 w-6 mb-2" />
              Send Campaign
            </Button>
            <Button variant="outline" className="h-20 flex flex-col">
              <Building2 className="h-6 w-6 mb-2" />
              Create Organization
            </Button>
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
};

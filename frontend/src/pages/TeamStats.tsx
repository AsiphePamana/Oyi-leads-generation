import React, { useEffect, useState } from 'react';
import { DashboardLayout } from '../components/layout/DashboardLayout';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { Users, Package, TrendingUp, AlertCircle, CheckCircle, ArrowLeft } from 'lucide-react';

interface TeamStats {
  current_members: number;
  max_members: number;
  remaining_slots: number;
  package_name: string;
  can_add_members: boolean;
}

export const TeamStats: React.FC = () => {
  const [stats, setStats] = useState<TeamStats | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchTeamStats();
  }, []);

  const fetchTeamStats = async () => {
    try {
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      
      // Get organization ID first
      const orgsResponse = await fetch('http://localhost:8000/api/v1/organizations/', {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });

      if (orgsResponse.ok) {
        const orgs = await orgsResponse.json();
        if (orgs.length > 0) {
          const orgId = orgs[0].id;
          
          // Fetch team stats
          const statsResponse = await fetch(`http://localhost:8000/api/v1/team/organizations/${orgId}/team-stats`, {
            headers: {
              'Authorization': `Bearer ${token}`
            }
          });

          if (statsResponse.ok) {
            const data = await statsResponse.json();
            setStats(data);
          }
        }
      }
    } catch (error) {
      console.error('Error fetching team stats:', error);
      // Set mock data for demo
      setStats({
        current_members: 1,
        max_members: 3,
        remaining_slots: 2,
        package_name: 'Basic',
        can_add_members: true
      });
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <DashboardLayout>
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary"></div>
        </div>
      </DashboardLayout>
    );
  }

  const percentage = stats ? (stats.current_members / stats.max_members) * 100 : 0;

  return (
    <DashboardLayout>
      <div className="max-w-4xl mx-auto space-y-6">
        {/* Header */}
        <div>
          <Button
            variant="outline"
            size="sm"
            onClick={() => window.location.href = '/dashboard'}
            className="mb-4"
          >
            <ArrowLeft className="h-4 w-4 mr-2" />
            Back to Dashboard
          </Button>
          <h1 className="text-3xl font-bold text-gray-900">Team & Package Statistics</h1>
          <p className="mt-2 text-gray-600">
            View your current package limits and team member usage
          </p>
        </div>

        {/* Main Stats Cards */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Current Members</CardTitle>
              <Users className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{stats?.current_members || 0}</div>
              <p className="text-xs text-muted-foreground">Active team members</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Package Limit</CardTitle>
              <Package className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{stats?.max_members || 0}</div>
              <p className="text-xs text-muted-foreground">Maximum allowed</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Remaining Slots</CardTitle>
              <TrendingUp className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{stats?.remaining_slots || 0}</div>
              <p className="text-xs text-muted-foreground">Available slots</p>
            </CardContent>
          </Card>
        </div>

        {/* Usage Progress */}
        <Card>
          <CardHeader>
            <CardTitle>Team Member Usage</CardTitle>
            <CardDescription>
              Your current usage of team member slots
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <div className="flex justify-between text-sm mb-2">
                <span className="font-medium">
                  {stats?.current_members} of {stats?.max_members} members
                </span>
                <span className="text-gray-600">{percentage.toFixed(0)}%</span>
              </div>
              <div className="w-full bg-gray-200 rounded-full h-4">
                <div
                  className={`h-4 rounded-full transition-all ${
                    percentage >= 90 ? 'bg-red-600' :
                    percentage >= 70 ? 'bg-yellow-600' :
                    'bg-green-600'
                  }`}
                  style={{ width: `${percentage}%` }}
                ></div>
              </div>
            </div>

            {stats?.can_add_members ? (
              <div className="flex items-start gap-3 p-4 bg-green-50 border border-green-200 rounded-lg">
                <CheckCircle className="h-5 w-5 text-green-600 mt-0.5" />
                <div>
                  <p className="font-medium text-green-900">You can add more members</p>
                  <p className="text-sm text-green-700">
                    You have {stats.remaining_slots} slot{stats.remaining_slots !== 1 ? 's' : ''} available to invite new team members.
                  </p>
                </div>
              </div>
            ) : (
              <div className="flex items-start gap-3 p-4 bg-red-50 border border-red-200 rounded-lg">
                <AlertCircle className="h-5 w-5 text-red-600 mt-0.5" />
                <div>
                  <p className="font-medium text-red-900">Team member limit reached</p>
                  <p className="text-sm text-red-700">
                    You've reached your maximum team member limit. Upgrade your package to add more members.
                  </p>
                </div>
              </div>
            )}
          </CardContent>
        </Card>

        {/* Package Information */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center">
              <Package className="h-5 w-5 mr-2" />
              Current Package: {stats?.package_name || 'Basic'}
            </CardTitle>
            <CardDescription>
              Your current subscription plan and its features
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="p-4 bg-gray-50 rounded-lg">
                <h4 className="font-medium text-gray-900 mb-2">Package Features</h4>
                <ul className="text-sm text-gray-600 space-y-1">
                  <li>✓ Up to {stats?.max_members} team members</li>
                  <li>✓ Lead management</li>
                  <li>✓ Email campaigns</li>
                  <li>✓ Basic analytics</li>
                </ul>
              </div>

              <div className="p-4 bg-blue-50 rounded-lg">
                <h4 className="font-medium text-blue-900 mb-2">Need More?</h4>
                <p className="text-sm text-blue-700 mb-3">
                  Upgrade to get more team members and advanced features
                </p>
                <Button size="sm" className="w-full">
                  View Upgrade Options
                </Button>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Available Packages */}
        <Card>
          <CardHeader>
            <CardTitle>Available Packages</CardTitle>
            <CardDescription>
              Compare packages and choose the one that fits your needs
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              {/* Basic */}
              <div className={`p-4 border-2 rounded-lg ${stats?.package_name === 'Basic' ? 'border-primary bg-primary/5' : 'border-gray-200'}`}>
                <h3 className="font-bold text-lg mb-2">Basic</h3>
                <p className="text-2xl font-bold mb-4">$49<span className="text-sm text-gray-600">/mo</span></p>
                <ul className="text-sm space-y-2 mb-4">
                  <li>✓ 3 team members</li>
                  <li>✓ 1,000 leads</li>
                  <li>✓ 2,000 emails</li>
                  <li>✓ Basic support</li>
                </ul>
                {stats?.package_name === 'Basic' && (
                  <div className="text-sm font-medium text-primary">Current Plan</div>
                )}
              </div>

              {/* Pro */}
              <div className={`p-4 border-2 rounded-lg ${stats?.package_name === 'Pro' ? 'border-primary bg-primary/5' : 'border-gray-200'}`}>
                <h3 className="font-bold text-lg mb-2">Pro</h3>
                <p className="text-2xl font-bold mb-4">$99<span className="text-sm text-gray-600">/mo</span></p>
                <ul className="text-sm space-y-2 mb-4">
                  <li>✓ 10 team members</li>
                  <li>✓ 5,000 leads</li>
                  <li>✓ 10,000 emails</li>
                  <li>✓ Priority support</li>
                </ul>
                {stats?.package_name === 'Pro' ? (
                  <div className="text-sm font-medium text-primary">Current Plan</div>
                ) : (
                  <Button size="sm" variant="outline" className="w-full">Upgrade</Button>
                )}
              </div>

              {/* Enterprise */}
              <div className={`p-4 border-2 rounded-lg ${stats?.package_name === 'Enterprise' ? 'border-primary bg-primary/5' : 'border-gray-200'}`}>
                <h3 className="font-bold text-lg mb-2">Enterprise</h3>
                <p className="text-2xl font-bold mb-4">$299<span className="text-sm text-gray-600">/mo</span></p>
                <ul className="text-sm space-y-2 mb-4">
                  <li>✓ 100 team members</li>
                  <li>✓ 50,000 leads</li>
                  <li>✓ 100,000 emails</li>
                  <li>✓ Dedicated support</li>
                </ul>
                {stats?.package_name === 'Enterprise' ? (
                  <div className="text-sm font-medium text-primary">Current Plan</div>
                ) : (
                  <Button size="sm" variant="outline" className="w-full">Upgrade</Button>
                )}
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Action Buttons */}
        <div className="flex gap-4">
          <Button
            onClick={() => window.location.href = '/team/invite'}
            disabled={!stats?.can_add_members}
            className="flex-1"
          >
            <Users className="h-4 w-4 mr-2" />
            Invite Team Member
          </Button>
          <Button
            variant="outline"
            onClick={() => window.location.href = '/team'}
            className="flex-1"
          >
            View Team
          </Button>
        </div>
      </div>
    </DashboardLayout>
  );
};

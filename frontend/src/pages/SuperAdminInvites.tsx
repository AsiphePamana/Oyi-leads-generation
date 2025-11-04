import React, { useEffect, useState } from 'react';
import { DashboardLayout } from '../components/layout/DashboardLayout';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { Shield, UserPlus, Mail, Clock, Check, X, Trash2 } from 'lucide-react';
import api from '../lib/api';

interface SuperAdmin {
  id: number;
  email: string;
  first_name: string;
  last_name: string;
  is_active: boolean;
  created_at: string;
  is_current_user: boolean;
}

interface Invitation {
  id: number;
  email: string;
  status: string;
  invited_by: string;
  created_at: string;
  expires_at: string;
  accepted_at: string | null;
}

export const SuperAdminInvites: React.FC = () => {
  const [superAdmins, setSuperAdmins] = useState<SuperAdmin[]>([]);
  const [invitations, setInvitations] = useState<Invitation[]>([]);
  const [loading, setLoading] = useState(true);
  const [showInviteForm, setShowInviteForm] = useState(false);
  const [inviteEmail, setInviteEmail] = useState('');
  const [inviteFirstName, setInviteFirstName] = useState('');
  const [inviteLastName, setInviteLastName] = useState('');

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const [adminsResponse, invitesResponse] = await Promise.all([
        api.get('/super-admin/super-admins'),
        api.get('/super-admin/super-admin-invitations')
      ]);

      setSuperAdmins(adminsResponse.data.super_admins || []);
      setInvitations(invitesResponse.data.invitations || []);
    } catch (error) {
      console.error('Error fetching data:', error);
    } finally {
      setLoading(false);
    }
  };

  const sendInvite = async () => {
    try {
      await api.post('/super-admin/invite-super-admin', {
        email: inviteEmail,
        first_name: inviteFirstName,
        last_name: inviteLastName
      });
      
      alert('Invitation sent successfully!');
      setShowInviteForm(false);
      setInviteEmail('');
      setInviteFirstName('');
      setInviteLastName('');
      fetchData();
    } catch (error: any) {
      console.error('Error sending invite:', error);
      const errorMessage = error.response?.data?.detail || 'Failed to send invitation';
      alert(errorMessage);
    }
  };

  const revokeAccess = async (userId: number) => {
    if (!confirm('Are you sure you want to revoke Super Admin access?')) return;

    try {
      await api.post('/super-admin/revoke-super-admin', { user_id: userId });
      alert('Super Admin access revoked');
      fetchData();
    } catch (error: any) {
      console.error('Error revoking access:', error);
      const errorMessage = error.response?.data?.detail || 'Failed to revoke access';
      alert(errorMessage);
    }
  };

  const cancelInvitation = async (inviteId: number) => {
    if (!confirm('Cancel this invitation?')) return;

    try {
      await api.delete(`/super-admin/cancel-invitation/${inviteId}`);
      alert('Invitation cancelled');
      fetchData();
    } catch (error: any) {
      console.error('Error cancelling invitation:', error);
      const errorMessage = error.response?.data?.detail || 'Failed to cancel invitation';
      alert(errorMessage);
    }
  };

  return (
    <DashboardLayout>
      <div className="p-8">
        <div className="flex justify-between items-center mb-6">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">Super Admin Management</h1>
            <p className="text-gray-600 mt-1">Invite and manage Super Admin users</p>
          </div>
          <Button onClick={() => setShowInviteForm(!showInviteForm)} className="flex items-center gap-2">
            <UserPlus className="h-4 w-4" />
            Invite Super Admin
          </Button>
        </div>

        {/* Invite Form */}
        {showInviteForm && (
          <Card className="mb-6">
            <CardHeader>
              <CardTitle>Invite New Super Admin</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Email</label>
                  <input
                    type="email"
                    value={inviteEmail}
                    onChange={(e) => setInviteEmail(e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md"
                    placeholder="admin@example.com"
                  />
                </div>
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">First Name</label>
                    <input
                      type="text"
                      value={inviteFirstName}
                      onChange={(e) => setInviteFirstName(e.target.value)}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md"
                      placeholder="John"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">Last Name</label>
                    <input
                      type="text"
                      value={inviteLastName}
                      onChange={(e) => setInviteLastName(e.target.value)}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md"
                      placeholder="Doe"
                    />
                  </div>
                </div>
                <div className="flex gap-2">
                  <Button onClick={sendInvite}>Send Invitation</Button>
                  <Button variant="outline" onClick={() => setShowInviteForm(false)}>Cancel</Button>
                </div>
              </div>
            </CardContent>
          </Card>
        )}

        {/* Current Super Admins */}
        <Card className="mb-6">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Shield className="h-5 w-5" />
              Current Super Admins ({superAdmins.length})
            </CardTitle>
          </CardHeader>
          <CardContent>
            {loading ? (
              <div className="text-center py-8">
                <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary mx-auto"></div>
              </div>
            ) : (
              <div className="space-y-3">
                {superAdmins.map((admin) => (
                  <div key={admin.id} className="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
                    <div className="flex items-center gap-3">
                      <div className="h-10 w-10 rounded-full bg-primary flex items-center justify-center text-white font-semibold">
                        {admin.first_name?.[0] || admin.email[0].toUpperCase()}
                      </div>
                      <div>
                        <p className="font-semibold text-gray-900">
                          {admin.first_name} {admin.last_name}
                          {admin.is_current_user && (
                            <span className="ml-2 text-xs bg-blue-100 text-blue-800 px-2 py-1 rounded">You</span>
                          )}
                        </p>
                        <p className="text-sm text-gray-600">{admin.email}</p>
                      </div>
                    </div>
                    <div className="flex items-center gap-2">
                      <span className={`text-xs px-2 py-1 rounded ${
                        admin.is_active ? 'bg-green-100 text-green-800' : 'bg-gray-100 text-gray-800'
                      }`}>
                        {admin.is_active ? 'Active' : 'Inactive'}
                      </span>
                      {!admin.is_current_user && (
                        <Button
                          size="sm"
                          variant="outline"
                          className="text-red-600 hover:text-red-700"
                          onClick={() => revokeAccess(admin.id)}
                        >
                          Revoke Access
                        </Button>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </CardContent>
        </Card>

        {/* Pending Invitations */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Mail className="h-5 w-5" />
              Pending Invitations ({invitations.filter(i => i.status === 'pending').length})
            </CardTitle>
          </CardHeader>
          <CardContent>
            {invitations.filter(i => i.status === 'pending').length === 0 ? (
              <p className="text-center text-gray-600 py-8">No pending invitations</p>
            ) : (
              <div className="space-y-3">
                {invitations.filter(i => i.status === 'pending').map((invite) => (
                  <div key={invite.id} className="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
                    <div>
                      <p className="font-semibold text-gray-900">{invite.email}</p>
                      <p className="text-sm text-gray-600">
                        Invited by {invite.invited_by} • Expires {new Date(invite.expires_at).toLocaleDateString()}
                      </p>
                    </div>
                    <div className="flex items-center gap-2">
                      <span className="bg-yellow-100 text-yellow-800 text-xs px-2 py-1 rounded flex items-center gap-1">
                        <Clock className="h-3 w-3" />
                        Pending
                      </span>
                      <Button
                        size="sm"
                        variant="outline"
                        className="text-red-600"
                        onClick={() => cancelInvitation(invite.id)}
                      >
                        <Trash2 className="h-4 w-4" />
                      </Button>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </DashboardLayout>
  );
};

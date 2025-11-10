import React, { useState, useEffect } from 'react';
import { DashboardLayout } from '../components/layout/DashboardLayout';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { UserPlus, ArrowLeft, CheckCircle } from 'lucide-react';
import { API_URL } from '../lib/api';

export const TeamInvite: React.FC = () => {
  const [formData, setFormData] = useState({
    email: '',
    first_name: '',
    last_name: '',
    organization_id: 0
  });
  const [loading, setLoading] = useState(false);
  const [success, setSuccess] = useState(false);
  const [error, setError] = useState('');
  const [organizationId, setOrganizationId] = useState<number | null>(null);

  // Fetch user's organization on mount
  useEffect(() => {
    const fetchOrganization = async () => {
      try {
        const token = localStorage.getItem('access_token') || localStorage.getItem('token');
        console.log('[TeamInvite] Fetching organizations...');
        
        const response = await fetch(`${API_URL}/organizations/`, {
          headers: { 'Authorization': `Bearer ${token}` }
        });
        
        console.log('[TeamInvite] Organizations response status:', response.status);
        
        if (response.ok) {
          const orgs = await response.json();
          console.log('[TeamInvite] Organizations fetched:', orgs);
          
          if (orgs && orgs.length > 0) {
            const orgId = orgs[0].id;
            console.log('[TeamInvite] Using organization ID:', orgId);
            setOrganizationId(orgId);
            setFormData(prev => ({ ...prev, organization_id: orgId }));
          } else {
            console.error('[TeamInvite] No organizations found');
            setError('No organization found. Please create an organization first.');
          }
        } else {
          const errorData = await response.text();
          console.error('[TeamInvite] Failed to fetch organizations:', errorData);
          setError('Failed to load organization. Please refresh the page.');
        }
      } catch (err) {
        console.error('[TeamInvite] Error fetching organization:', err);
        setError('Failed to load organization. Please check your connection.');
      }
    };
    
    fetchOrganization();
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    setSuccess(false);

    console.log('[TeamInvite] Submitting invitation with data:', formData);

    try {
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      console.log('[TeamInvite] Sending request to backend...');
      
      const response = await fetch(`${API_URL}/team/invite-team-member`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(formData)
      });

      console.log('[TeamInvite] Response status:', response.status);
      
      // Get response text first, then try to parse as JSON
      const responseText = await response.text();
      console.log('[TeamInvite] Response text:', responseText);
      
      let data;
      try {
        data = JSON.parse(responseText);
        console.log('[TeamInvite] Response data:', data);
      } catch (jsonError) {
        console.error('[TeamInvite] Failed to parse response as JSON:', jsonError);
        
        if (response.status >= 500) {
          setError(`Server error occurred: ${responseText.substring(0, 100)}`);
          setLoading(false);
          return;
        }
        
        setError('Unexpected response from server.');
        setLoading(false);
        return;
      }

      if (response.ok) {
        setSuccess(true);
        setFormData({
          email: '',
          first_name: '',
          last_name: '',
          organization_id: organizationId || 0
        });
        setTimeout(() => {
          window.location.href = '/team';
        }, 2000);
      } else {
        // Handle different error types with specific messages
        let errorMessage = 'Failed to send invitation';
        
        if (response.status === 403) {
          if (typeof data.detail === 'string' && data.detail.includes('organization owners')) {
            errorMessage = "You don't have permission to invite team members. Only organization owners and admins can invite members.";
          } else if (typeof data.detail === 'string' && data.detail.includes('access to this organization')) {
            errorMessage = "You don't have access to this organization.";
          } else {
            errorMessage = 'Permission denied: ' + (typeof data.detail === 'string' ? data.detail : JSON.stringify(data.detail));
          }
        } else if (response.status === 400) {
          if (typeof data.detail === 'string') {
            if (data.detail.includes('already a member')) {
              errorMessage = 'This email is already a member of your organization.';
            } else if (data.detail.includes('Pending invitation')) {
              errorMessage = 'This person already has a pending invitation. Please wait for them to accept or cancel the existing invitation.';
            } else if (data.detail.includes('Team member limit reached')) {
              errorMessage = data.detail; // Show the full limit message
            } else {
              errorMessage = data.detail;
            }
          } else {
            errorMessage = 'Invalid request: ' + JSON.stringify(data.detail);
          }
        } else if (response.status === 401) {
          errorMessage = 'Your session has expired. Please log in again.';
          setTimeout(() => window.location.href = '/login', 2000);
        } else if (response.status === 404) {
          errorMessage = 'Organization not found. Please refresh the page.';
        } else if (response.status >= 500) {
          errorMessage = 'Server error. Please try again later or contact support.';
        } else {
          errorMessage = typeof data.detail === 'string' 
            ? data.detail 
            : data.detail?.message || JSON.stringify(data.detail) || 'Failed to send invitation';
        }
        
        setError(errorMessage);
        console.error('[TeamInvite] API Error Response:', {
          status: response.status,
          data: data,
          message: errorMessage
        });
      }
    } catch (error: any) {
      console.error('[TeamInvite] Network error:', error);
      
      // Handle network errors
      if (error.name === 'TypeError' && error.message.includes('fetch')) {
        setError('Unable to connect to server. Please check your internet connection and try again.');
      } else if (error.message) {
        setError(`Network error: ${error.message}`);
      } else {
        setError('An unexpected error occurred. Please try again.');
      }
    } finally {
      setLoading(false);
    }
  };
  
  // Add field-level validation
  const handleEmailBlur = (e: React.FocusEvent<HTMLInputElement>) => {
    const email = e.target.value;
    const emailPattern = /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/;
    
    if (email && !emailPattern.test(email)) {
      setError('Please enter a valid email address');
    } else if (error && error.includes('valid email')) {
      setError(''); // Clear email validation error
    }
  };
  
  const handleInputChange = (field: string, value: string) => {
    setFormData(prev => ({ ...prev, [field]: value }));
    // Clear error when user starts typing
    if (error) {
      setError('');
    }
  };

  return (
    <DashboardLayout>
      <div className="max-w-2xl mx-auto space-y-6">
        {/* Header */}
        <div>
          <Button
            variant="outline"
            size="sm"
            onClick={() => window.location.href = '/team'}
            className="mb-4"
          >
            <ArrowLeft className="h-4 w-4 mr-2" />
            Back to Team
          </Button>
          <h1 className="text-3xl font-bold text-gray-900">Invite Team Member</h1>
          <p className="mt-2 text-gray-600">
            Send an invitation to add a new member to your team
          </p>
        </div>

        {/* Success Message */}
        {success && (
          <Card className="bg-green-50 border-green-200">
            <CardContent className="flex items-center gap-3 py-4">
              <CheckCircle className="h-5 w-5 text-green-600" />
              <div>
                <p className="font-medium text-green-900">Invitation sent successfully!</p>
                <p className="text-sm text-green-700">The team member will receive an email invitation.</p>
              </div>
            </CardContent>
          </Card>
        )}

        {/* Error Message */}
        {error && (
          <Card className="bg-red-50 border-red-200">
            <CardContent className="py-4">
              <p className="text-red-900 font-medium">{error}</p>
            </CardContent>
          </Card>
        )}

        {/* Invitation Form */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center">
              <UserPlus className="h-5 w-5 mr-2" />
              Team Member Details
            </CardTitle>
            <CardDescription>
              Enter the details of the person you want to invite to your team
            </CardDescription>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleSubmit} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Email Address *
                </label>
                <input
                  type="email"
                  required
                  value={formData.email}
                  onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
                  placeholder="colleague@example.com"
                />
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    First Name *
                  </label>
                  <input
                    type="text"
                    required
                    value={formData.first_name}
                    onChange={(e) => setFormData({ ...formData, first_name: e.target.value })}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
                    placeholder="John"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Last Name *
                  </label>
                  <input
                    type="text"
                    required
                    value={formData.last_name}
                    onChange={(e) => setFormData({ ...formData, last_name: e.target.value })}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
                    placeholder="Doe"
                  />
                </div>
              </div>

              <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                <h4 className="font-medium text-blue-900 mb-2">What happens next?</h4>
                <ul className="text-sm text-blue-800 space-y-1">
                  <li>• The invitee will receive an email invitation</li>
                  <li>• They can accept and create their account</li>
                  <li>• Once accepted, they'll have access to your organization</li>
                  <li>• You can manage their permissions from the team page</li>
                </ul>
              </div>

              <div className="flex gap-3 pt-4">
                <Button
                  type="submit"
                  disabled={loading}
                  className="flex-1"
                >
                  {loading ? (
                    <>
                      <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                      Sending...
                    </>
                  ) : (
                    <>
                      <UserPlus className="h-4 w-4 mr-2" />
                      Send Invitation
                    </>
                  )}
                </Button>
                <Button
                  type="button"
                  variant="outline"
                  onClick={() => window.location.href = '/team'}
                >
                  Cancel
                </Button>
              </div>
            </form>
          </CardContent>
        </Card>

        {/* Info Card */}
        <Card className="bg-gray-50">
          <CardHeader>
            <CardTitle className="text-lg">Team Member Limits</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-sm text-gray-600">
              Your current package allows a specific number of team members. 
              Check your package details to see how many more members you can invite.
            </p>
            <Button
              variant="outline"
              size="sm"
              className="mt-4"
              onClick={() => window.location.href = '/team/stats'}
            >
              View Package Limits
            </Button>
          </CardContent>
        </Card>
      </div>
    </DashboardLayout>
  );
};

import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { DashboardLayout } from '../components/layout/DashboardLayout';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { Input } from '../components/ui/Input';
import { leadApi, LeadCreate } from '../services/leadApi';
import { organizationsAPI } from '../lib/api';
import { AlertCircle } from 'lucide-react';

export const ManualLeadEntry: React.FC = () => {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [organizationId, setOrganizationId] = useState<number | null>(null);
  const [loadingOrg, setLoadingOrg] = useState(true);
  const [orgError, setOrgError] = useState<string | null>(null);

  const [formData, setFormData] = useState<LeadCreate>({
    first_name: '',
    last_name: '',
    email: '',
    phone: '',
    company: '',
    job_title: '',
    status: 'new',
    priority: 'medium',
    estimated_value: undefined,
    organization_id: 0, // Will be set from fetched organization
    notes: '',
    website: '',
    linkedin_profile: '',
    lead_score: 0,
  });

  // Fetch organization ID
  useEffect(() => {
    const fetchOrganization = async () => {
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      if (!token) {
        setOrgError('Not authenticated');
        setLoadingOrg(false);
        return;
      }

      try {
        const response = await organizationsAPI.list();
        const orgs = response.data;
        if (orgs && orgs.length > 0) {
          setOrganizationId(orgs[0].id);
          setFormData(prev => ({ ...prev, organization_id: orgs[0].id }));
          setOrgError(null);
        } else {
          setOrgError('No organization found. Please create an organization first.');
        }
      } catch (err: any) {
        console.error('Error fetching organization:', err);
        setOrgError(err.response?.data?.detail || 'Failed to load organization');
      } finally {
        setLoadingOrg(false);
      }
    };
    fetchOrganization();
  }, []);

  const handleCreateOrganization = async () => {
    const orgName = prompt('Enter your organization name:', 'My Organization');
    if (!orgName) return;

    setLoadingOrg(true);
    try {
      const response = await organizationsAPI.create({ name: orgName } as any);
      setOrganizationId(response.data.id);
      setFormData(prev => ({ ...prev, organization_id: response.data.id }));
      setOrgError(null);
      alert(`Organization "${orgName}" created successfully!`);
    } catch (err: any) {
      console.error('Error creating organization:', err);
      alert(err.response?.data?.detail || 'Failed to create organization');
    } finally {
      setLoadingOrg(false);
    }
  };

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement | HTMLTextAreaElement>) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value === '' ? undefined : value
    }));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    setSuccess('');

    try {
      await leadApi.createLead(formData);
      setSuccess('Lead created successfully!');
      
      // Reset form
      setFormData({
        first_name: '',
        last_name: '',
        email: '',
        phone: '',
        company: '',
        job_title: '',
        status: 'new',
        priority: 'medium',
        estimated_value: undefined,
        organization_id: organizationId || 0,
        notes: '',
        website: '',
        linkedin_profile: '',
        lead_score: 0,
      });

      // Redirect to leads list after 1.5 seconds
      setTimeout(() => {
        navigate('/leads');
      }, 1500);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to create lead. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <DashboardLayout>
      <div className="max-w-4xl mx-auto">
        <div className="mb-6">
          <h1 className="text-3xl font-bold text-gray-900">Add New Lead</h1>
          <p className="mt-2 text-gray-600">
            Manually enter lead information to add them to your database
          </p>
        </div>

        {/* Organization Error */}
        {orgError && (
          <Card className="border-red-200 bg-red-50">
            <CardContent className="pt-6">
              <div className="flex items-center gap-3">
                <AlertCircle className="h-5 w-5 text-red-600" />
                <div className="flex-1">
                  <p className="text-sm font-medium text-red-900">{orgError}</p>
                </div>
                {orgError.includes('No organization found') && (
                  <Button size="sm" onClick={handleCreateOrganization} disabled={loadingOrg}>
                    {loadingOrg ? 'Creating...' : 'Create Organization'}
                  </Button>
                )}
              </div>
            </CardContent>
          </Card>
        )}

        <Card>
          <CardHeader>
            <CardTitle>Lead Information</CardTitle>
            <CardDescription>
              Fill in the details below to create a new lead
            </CardDescription>
          </CardHeader>
          <CardContent>
            {loadingOrg ? (
              <div className="text-center py-12">
                <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
                <p className="text-gray-600 mt-4">Loading...</p>
              </div>
            ) : (
              <form onSubmit={handleSubmit} className="space-y-6">
                {error && (
                  <div className="bg-red-50 border border-red-200 text-red-600 px-4 py-3 rounded-md text-sm">
                    {error}
                  </div>
                )}

                {success && (
                  <div className="bg-green-50 border border-green-200 text-green-600 px-4 py-3 rounded-md text-sm">
                    {success}
                  </div>
                )}

              {/* Contact Information */}
              <div>
                <h3 className="text-lg font-medium text-gray-900 mb-4">Contact Information</h3>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <label htmlFor="first_name" className="block text-sm font-medium text-gray-700 mb-1">
                      First Name <span className="text-red-500">*</span>
                    </label>
                    <Input
                      id="first_name"
                      name="first_name"
                      type="text"
                      value={formData.first_name}
                      onChange={handleChange}
                      placeholder="John"
                      required
                    />
                  </div>

                  <div>
                    <label htmlFor="last_name" className="block text-sm font-medium text-gray-700 mb-1">
                      Last Name <span className="text-red-500">*</span>
                    </label>
                    <Input
                      id="last_name"
                      name="last_name"
                      type="text"
                      value={formData.last_name}
                      onChange={handleChange}
                      placeholder="Doe"
                      required
                    />
                  </div>

                  <div>
                    <label htmlFor="email" className="block text-sm font-medium text-gray-700 mb-1">
                      Email <span className="text-red-500">*</span>
                    </label>
                    <Input
                      id="email"
                      name="email"
                      type="email"
                      value={formData.email}
                      onChange={handleChange}
                      placeholder="john.doe@company.com"
                      required
                    />
                  </div>

                  <div>
                    <label htmlFor="phone" className="block text-sm font-medium text-gray-700 mb-1">
                      Phone
                    </label>
                    <Input
                      id="phone"
                      name="phone"
                      type="tel"
                      value={formData.phone || ''}
                      onChange={handleChange}
                      placeholder="+1 (555) 123-4567"
                    />
                  </div>
                </div>
              </div>

              {/* Company Information */}
              <div>
                <h3 className="text-lg font-medium text-gray-900 mb-4">Company Information</h3>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <label htmlFor="company" className="block text-sm font-medium text-gray-700 mb-1">
                      Company Name
                    </label>
                    <Input
                      id="company"
                      name="company"
                      type="text"
                      value={formData.company || ''}
                      onChange={handleChange}
                      placeholder="Acme Inc."
                    />
                  </div>

                  <div>
                    <label htmlFor="job_title" className="block text-sm font-medium text-gray-700 mb-1">
                      Job Title
                    </label>
                    <Input
                      id="job_title"
                      name="job_title"
                      type="text"
                      value={formData.job_title || ''}
                      onChange={handleChange}
                      placeholder="Marketing Manager"
                    />
                  </div>

                  <div>
                    <label htmlFor="website" className="block text-sm font-medium text-gray-700 mb-1">
                      Website
                    </label>
                    <Input
                      id="website"
                      name="website"
                      type="url"
                      value={formData.website || ''}
                      onChange={handleChange}
                      placeholder="https://company.com"
                    />
                  </div>

                  <div>
                    <label htmlFor="linkedin_profile" className="block text-sm font-medium text-gray-700 mb-1">
                      LinkedIn Profile
                    </label>
                    <Input
                      id="linkedin_profile"
                      name="linkedin_profile"
                      type="url"
                      value={formData.linkedin_profile || ''}
                      onChange={handleChange}
                      placeholder="https://linkedin.com/in/johndoe"
                    />
                  </div>
                </div>
              </div>

              {/* Lead Details */}
              <div>
                <h3 className="text-lg font-medium text-gray-900 mb-4">Lead Details</h3>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  <div>
                    <label htmlFor="status" className="block text-sm font-medium text-gray-700 mb-1">
                      Status
                    </label>
                    <select
                      id="status"
                      name="status"
                      value={formData.status}
                      onChange={handleChange}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    >
                      <option value="new">New</option>
                      <option value="contacted">Contacted</option>
                      <option value="qualified">Qualified</option>
                      <option value="proposal">Proposal</option>
                      <option value="negotiation">Negotiation</option>
                      <option value="closed_won">Closed Won</option>
                      <option value="closed_lost">Closed Lost</option>
                      <option value="nurturing">Nurturing</option>
                      <option value="unqualified">Unqualified</option>
                    </select>
                  </div>

                  <div>
                    <label htmlFor="priority" className="block text-sm font-medium text-gray-700 mb-1">
                      Priority
                    </label>
                    <select
                      id="priority"
                      name="priority"
                      value={formData.priority}
                      onChange={handleChange}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    >
                      <option value="low">Low</option>
                      <option value="medium">Medium</option>
                      <option value="high">High</option>
                      <option value="urgent">Urgent</option>
                    </select>
                  </div>

                  <div>
                    <label htmlFor="estimated_value" className="block text-sm font-medium text-gray-700 mb-1">
                      Estimated Value ($)
                    </label>
                    <Input
                      id="estimated_value"
                      name="estimated_value"
                      type="number"
                      step="0.01"
                      min="0"
                      value={formData.estimated_value || ''}
                      onChange={handleChange}
                      placeholder="10000.00"
                    />
                  </div>
                </div>
              </div>

              {/* Notes */}
              <div>
                <label htmlFor="notes" className="block text-sm font-medium text-gray-700 mb-1">
                  Notes
                </label>
                <textarea
                  id="notes"
                  name="notes"
                  value={formData.notes || ''}
                  onChange={handleChange}
                  rows={4}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                  placeholder="Additional notes about this lead..."
                />
              </div>

                {/* Form Actions */}
                <div className="flex justify-end space-x-4">
                  <Button
                    type="button"
                    variant="outline"
                    onClick={() => navigate('/leads')}
                    disabled={loading}
                  >
                    Cancel
                  </Button>
                  <Button type="submit" disabled={loading || !organizationId}>
                    {loading ? 'Creating...' : 'Create Lead'}
                  </Button>
                </div>
              </form>
            )}
          </CardContent>
        </Card>
      </div>
    </DashboardLayout>
  );
};

export default ManualLeadEntry;

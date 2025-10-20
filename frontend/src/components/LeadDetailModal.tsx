import React, { useState, useEffect } from 'react';
import { leadApi, Lead, LeadUpdate } from '../services/leadApi';
import { Button } from './ui/Button';
import { Input } from './ui/Input';

interface LeadDetailModalProps {
  leadId: number;
  onClose: () => void;
  onUpdate?: () => void;
  initialEditMode?: boolean;
}

export const LeadDetailModal: React.FC<LeadDetailModalProps> = ({ leadId, onClose, onUpdate, initialEditMode = false }) => {
  const [lead, setLead] = useState<Lead | null>(null);
  const [loading, setLoading] = useState(true);
  const [editing, setEditing] = useState(initialEditMode);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');
  const [editData, setEditData] = useState<LeadUpdate>({});

  useEffect(() => {
    fetchLead();
  }, [leadId]);

  const fetchLead = async () => {
    try {
      const response = await leadApi.getLead(leadId);
      setLead(response.data);
      setEditData({
        first_name: response.data.first_name,
        last_name: response.data.last_name,
        email: response.data.email,
        phone: response.data.phone,
        company: response.data.company,
        job_title: response.data.job_title,
        status: response.data.status,
        priority: response.data.priority,
        estimated_value: response.data.estimated_value,
        notes: response.data.notes,
        website: response.data.website,
        linkedin_profile: response.data.linkedin_profile,
      });
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to load lead');
    } finally {
      setLoading(false);
    }
  };

  const handleSave = async () => {
    setSaving(true);
    setError('');

    try {
      await leadApi.updateLead(leadId, editData);
      await fetchLead();
      setEditing(false);
      onUpdate?.();
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to update lead');
    } finally {
      setSaving(false);
    }
  };

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement | HTMLTextAreaElement>) => {
    const { name, value } = e.target;
    setEditData(prev => ({
      ...prev,
      [name]: value === '' ? undefined : value
    }));
  };

  const getStatusColor = (status: string) => {
    const colors: Record<string, string> = {
      new: 'bg-blue-100 text-blue-800',
      contacted: 'bg-yellow-100 text-yellow-800',
      qualified: 'bg-green-100 text-green-800',
      proposal: 'bg-purple-100 text-purple-800',
      negotiation: 'bg-orange-100 text-orange-800',
      closed_won: 'bg-green-500 text-white',
      closed_lost: 'bg-red-100 text-red-800',
      nurturing: 'bg-indigo-100 text-indigo-800',
      unqualified: 'bg-gray-100 text-gray-800',
    };
    return colors[status] || 'bg-gray-100 text-gray-800';
  };

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-lg max-w-4xl w-full max-h-[90vh] overflow-y-auto">
        {/* Header */}
        <div className="sticky top-0 bg-white border-b px-6 py-4 flex justify-between items-center">
          <h2 className="text-2xl font-bold text-gray-900">
            {loading ? 'Loading...' : `${lead?.first_name} ${lead?.last_name}`}
          </h2>
          <button
            onClick={onClose}
            className="text-gray-400 hover:text-gray-600"
          >
            <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>

        {/* Content */}
        <div className="p-6">
          {loading ? (
            <div className="text-center py-12">
              <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary mx-auto"></div>
              <p className="mt-4 text-gray-600">Loading lead details...</p>
            </div>
          ) : error && !lead ? (
            <div className="text-center py-12">
              <p className="text-red-600">{error}</p>
              <Button className="mt-4" onClick={fetchLead}>
                Retry
              </Button>
            </div>
          ) : lead && (
            <div className="space-y-6">
              {error && (
                <div className="bg-red-50 border border-red-200 text-red-600 px-4 py-3 rounded-md text-sm">
                  {error}
                </div>
              )}

              {/* Quick Stats */}
              <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                <div className="bg-gray-50 p-4 rounded-lg">
                  <p className="text-sm text-gray-600">Status</p>
                  <span className={`mt-1 px-2 py-1 inline-flex text-xs leading-5 font-semibold rounded-full ${getStatusColor(lead.status)}`}>
                    {lead.status}
                  </span>
                </div>
                <div className="bg-gray-50 p-4 rounded-lg">
                  <p className="text-sm text-gray-600">Priority</p>
                  <p className="mt-1 text-lg font-semibold capitalize">{lead.priority}</p>
                </div>
                <div className="bg-gray-50 p-4 rounded-lg">
                  <p className="text-sm text-gray-600">Lead Score</p>
                  <div className="flex items-center mt-1">
                    <span className="text-lg font-semibold mr-2">{lead.lead_score}</span>
                    <div className="flex-1 bg-gray-200 rounded-full h-2">
                      <div
                        className="bg-blue-600 h-2 rounded-full"
                        style={{ width: `${lead.lead_score}%` }}
                      ></div>
                    </div>
                  </div>
                </div>
                <div className="bg-gray-50 p-4 rounded-lg">
                  <p className="text-sm text-gray-600">Days Since Created</p>
                  <p className="mt-1 text-lg font-semibold">{lead.days_since_created || 0}</p>
                </div>
              </div>

              {/* Edit Mode Toggle */}
              <div className="flex justify-end">
                {!editing ? (
                  <Button onClick={() => setEditing(true)}>
                    Edit Lead
                  </Button>
                ) : (
                  <div className="space-x-2">
                    <Button variant="outline" onClick={() => setEditing(false)}>
                      Cancel
                    </Button>
                    <Button onClick={handleSave} disabled={saving}>
                      {saving ? 'Saving...' : 'Save Changes'}
                    </Button>
                  </div>
                )}
              </div>

              {/* Lead Details */}
              <div className="space-y-6">
                {/* Contact Information */}
                <div>
                  <h3 className="text-lg font-semibold text-gray-900 mb-4">Contact Information</h3>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">First Name</label>
                      {editing ? (
                        <Input
                          name="first_name"
                          value={editData.first_name || ''}
                          onChange={handleChange}
                        />
                      ) : (
                        <p className="text-gray-900">{lead.first_name}</p>
                      )}
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">Last Name</label>
                      {editing ? (
                        <Input
                          name="last_name"
                          value={editData.last_name || ''}
                          onChange={handleChange}
                        />
                      ) : (
                        <p className="text-gray-900">{lead.last_name}</p>
                      )}
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">Email</label>
                      {editing ? (
                        <Input
                          name="email"
                          type="email"
                          value={editData.email || ''}
                          onChange={handleChange}
                        />
                      ) : (
                        <p className="text-gray-900">{lead.email}</p>
                      )}
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">Phone</label>
                      {editing ? (
                        <Input
                          name="phone"
                          value={editData.phone || ''}
                          onChange={handleChange}
                        />
                      ) : (
                        <p className="text-gray-900">{lead.phone || '-'}</p>
                      )}
                    </div>
                  </div>
                </div>

                {/* Company Information */}
                <div>
                  <h3 className="text-lg font-semibold text-gray-900 mb-4">Company Information</h3>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">Company</label>
                      {editing ? (
                        <Input
                          name="company"
                          value={editData.company || ''}
                          onChange={handleChange}
                        />
                      ) : (
                        <p className="text-gray-900">{lead.company || '-'}</p>
                      )}
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">Job Title</label>
                      {editing ? (
                        <Input
                          name="job_title"
                          value={editData.job_title || ''}
                          onChange={handleChange}
                        />
                      ) : (
                        <p className="text-gray-900">{lead.job_title || '-'}</p>
                      )}
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">Website</label>
                      {editing ? (
                        <Input
                          name="website"
                          value={editData.website || ''}
                          onChange={handleChange}
                        />
                      ) : (
                        <p className="text-gray-900">
                          {lead.website ? (
                            <a href={lead.website} target="_blank" rel="noopener noreferrer" className="text-blue-600 hover:underline">
                              {lead.website}
                            </a>
                          ) : '-'}
                        </p>
                      )}
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">LinkedIn</label>
                      {editing ? (
                        <Input
                          name="linkedin_profile"
                          value={editData.linkedin_profile || ''}
                          onChange={handleChange}
                        />
                      ) : (
                        <p className="text-gray-900">
                          {lead.linkedin_profile ? (
                            <a href={lead.linkedin_profile} target="_blank" rel="noopener noreferrer" className="text-blue-600 hover:underline">
                              View Profile
                            </a>
                          ) : '-'}
                        </p>
                      )}
                    </div>
                  </div>
                </div>

                {/* Lead Details */}
                <div>
                  <h3 className="text-lg font-semibold text-gray-900 mb-4">Lead Details</h3>
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">Status</label>
                      {editing ? (
                        <select
                          name="status"
                          value={editData.status}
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
                      ) : (
                        <p className="text-gray-900 capitalize">{lead.status}</p>
                      )}
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">Priority</label>
                      {editing ? (
                        <select
                          name="priority"
                          value={editData.priority}
                          onChange={handleChange}
                          className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                        >
                          <option value="low">Low</option>
                          <option value="medium">Medium</option>
                          <option value="high">High</option>
                          <option value="urgent">Urgent</option>
                        </select>
                      ) : (
                        <p className="text-gray-900 capitalize">{lead.priority}</p>
                      )}
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">Estimated Value</label>
                      {editing ? (
                        <Input
                          name="estimated_value"
                          type="number"
                          step="0.01"
                          value={editData.estimated_value || ''}
                          onChange={handleChange}
                        />
                      ) : (
                        <p className="text-gray-900">
                          {lead.estimated_value ? `$${Number(lead.estimated_value).toLocaleString()}` : '-'}
                        </p>
                      )}
                    </div>
                  </div>
                </div>

                {/* Notes */}
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Notes</label>
                  {editing ? (
                    <textarea
                      name="notes"
                      value={editData.notes || ''}
                      onChange={handleChange}
                      rows={4}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    />
                  ) : (
                    <p className="text-gray-900 whitespace-pre-wrap">{lead.notes || 'No notes'}</p>
                  )}
                </div>

                {/* Metadata */}
                <div className="border-t pt-4">
                  <h3 className="text-lg font-semibold text-gray-900 mb-4">Timeline</h3>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
                    <div>
                      <p className="text-gray-600">Created</p>
                      <p className="text-gray-900">{new Date(lead.created_at).toLocaleString()}</p>
                    </div>
                    <div>
                      <p className="text-gray-600">Last Updated</p>
                      <p className="text-gray-900">{new Date(lead.updated_at).toLocaleString()}</p>
                    </div>
                    {lead.last_contacted_at && (
                      <div>
                        <p className="text-gray-600">Last Contacted</p>
                        <p className="text-gray-900">{new Date(lead.last_contacted_at).toLocaleString()}</p>
                      </div>
                    )}
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default LeadDetailModal;

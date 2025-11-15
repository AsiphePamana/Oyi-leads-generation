import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { DashboardLayout } from '../components/layout/DashboardLayout';
import { Card } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { Input } from '../components/ui/Input';
import { leadApi, Lead, LeadFilters } from '../services/leadApi';
import { LeadImportModal } from '../components/LeadImportModal';
import { LeadDetailModal } from '../components/LeadDetailModal';
import { SendEmailModal } from '../components/SendEmailModal';
import { organizationsAPI, API_BASE_URL } from '../lib/api';
import { Download, Upload, FileSpreadsheet } from 'lucide-react';

export const Leads: React.FC = () => {
  const navigate = useNavigate();
  const [leads, setLeads] = useState<Lead[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [pages, setPages] = useState(1);
  
  // Filters
  const [search, setSearch] = useState('');
  const [statusFilter, setStatusFilter] = useState<string>('');
  const [priorityFilter, setPriorityFilter] = useState<string>('');
  const [selectedLeads, setSelectedLeads] = useState<number[]>([]);
  
  // Import/Export
  const [showImportModal, setShowImportModal] = useState(false);
  const [organizationId, setOrganizationId] = useState<number | null>(null);
  const [exporting, setExporting] = useState(false);
  const [showExportMenu, setShowExportMenu] = useState(false);
  
  // View/Edit Modal
  const [selectedLeadId, setSelectedLeadId] = useState<number | null>(null);
  const [showLeadModal, setShowLeadModal] = useState(false);
  const [modalEditMode, setModalEditMode] = useState(false);
  
  // Email Modal
  const [showEmailModal, setShowEmailModal] = useState(false);
  const [emailLeadIds, setEmailLeadIds] = useState<number[]>([]);

  const limit = 20;

  // Fetch organization ID
  useEffect(() => {
    const fetchOrganization = async () => {
      // Check if user is authenticated
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      if (!token) {
        console.log('No token found, skipping organization fetch');
        return;
      }

      try {
        const response = await organizationsAPI.list();
        const orgs = response.data;
        if (orgs && orgs.length > 0) {
          setOrganizationId(orgs[0].id);
        }
      } catch (err: any) {
        console.error('Error fetching organization:', err);
      }
    };
    fetchOrganization();
  }, []);

  const fetchLeads = async () => {
    setLoading(true);
    setError('');
    
    try {
      const filters: LeadFilters = {
        skip: (page - 1) * limit,
        limit,
        sort_by: 'created_at',
        sort_order: 'desc',
      };

      if (search) filters.search = search;
      if (statusFilter) filters.email_outreach_status = [statusFilter];
      if (priorityFilter) filters.priority = [priorityFilter];

      const response = await leadApi.getLeads(filters);
      setLeads(response.data.leads);
      setTotal(response.data.total);
      setPages(response.data.pages);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to load leads');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchLeads();
  }, [page, search, statusFilter, priorityFilter]);

  // Close export menu when clicking outside
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      const target = event.target as HTMLElement;
      if (showExportMenu && !target.closest('.export-menu-container')) {
        setShowExportMenu(false);
      }
    };

    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, [showExportMenu]);

  const handleDelete = async (id: number) => {
    if (!window.confirm('Are you sure you want to delete this lead?')) return;

    try {
      await leadApi.deleteLead(id);
      fetchLeads();
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Failed to delete lead');
    }
  };

  const toggleSelectLead = (id: number) => {
    setSelectedLeads(prev =>
      prev.includes(id) ? prev.filter(l => l !== id) : [...prev, id]
    );
  };

  const toggleSelectAll = () => {
    if (selectedLeads.length === leads.length) {
      setSelectedLeads([]);
    } else {
      setSelectedLeads(leads.map(l => l.id));
    }
  };

  const handleExport = async (format: 'csv' | 'excel') => {
    setShowExportMenu(false);
    if (!organizationId) {
      alert('Organization not loaded');
      return;
    }

    try {
      setExporting(true);
      const params = new URLSearchParams();
      
      // If leads are selected, export only those leads
      if (selectedLeads.length > 0) {
        params.append('lead_ids', selectedLeads.join(','));
        console.log(`Exporting ${selectedLeads.length} selected leads:`, selectedLeads);
      } else {
        // Export all leads with filters
        params.append('organization_id', organizationId.toString());
        if (search) params.append('search', search);
        if (statusFilter) params.append('status', statusFilter);
        if (priorityFilter) params.append('priority', priorityFilter);
        console.log('Exporting all leads with filters');
      }

      const endpoint = format === 'csv' ? '/leads/export/csv' : '/leads/export/excel';
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      if (!token) {
        alert('Please login to export leads');
        return;
      }

      const fullUrl = `${API_BASE_URL}/api/v1${endpoint}?${params.toString()}`;
      
      console.log('Exporting leads:', { 
        format, 
        endpoint, 
        fullUrl, 
        organizationId,
        selectedCount: selectedLeads.length 
      });
      
      const response = await fetch(fullUrl, {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });

      if (!response.ok) {
        const errorText = await response.text();
        console.error('Export failed:', response.status, errorText);
        throw new Error(`Export failed: ${response.status} - ${errorText}`);
      }

      const blob = await response.blob();
      console.log('Export successful, blob size:', blob.size);
      
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      const extensions: Record<string, string> = { csv: 'csv', excel: 'xlsx' };
      a.download = `leads_export_${new Date().toISOString().split('T')[0]}.${extensions[format]}`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
      
      alert('Export successful!');
    } catch (err: any) {
      console.error('Export error:', err);
      alert(`Failed to export leads: ${err.message || 'Unknown error'}`);
    } finally {
      setExporting(false);
    }
  };

  const handleBulkAssign = async () => {
    // TODO: Implement bulk assign functionality
    alert('Bulk assign functionality coming soon!');
  };

  const handleBulkStatusChange = async () => {
    const newStatus = prompt('Enter new status (new, contacted, qualified, proposal, negotiation, closed_won, closed_lost, nurturing, unqualified):');
    if (!newStatus) return;

    try {
      // Update each selected lead
      await Promise.all(
        selectedLeads.map(id => 
          leadApi.updateLead(id, { status: newStatus })
        )
      );
      alert(`Successfully updated ${selectedLeads.length} lead(s)`);
      setSelectedLeads([]);
      fetchLeads();
    } catch (err: any) {
      alert('Failed to update leads: ' + (err.response?.data?.detail || err.message));
    }
  };

  const handleSendEmail = (leadId: number) => {
    // Navigate to campaigns page with selected lead
    navigate('/campaigns', { state: { selectedLeads: [leadId], openWizard: true } });
  };

  const handleViewLead = (leadId: number) => {
    setSelectedLeadId(leadId);
    setModalEditMode(false);
    setShowLeadModal(true);
  };

  const handleEditLead = (leadId: number) => {
    setSelectedLeadId(leadId);
    setModalEditMode(true);
    setShowLeadModal(true);
  };

  const handleCloseModal = () => {
    setShowLeadModal(false);
    setSelectedLeadId(null);
    setModalEditMode(false);
    fetchLeads(); // Refresh leads in case of updates
  };

  const handleBulkSendEmail = () => {
    if (selectedLeads.length === 0) {
      alert('Please select at least one lead');
      return;
    }
    // Navigate to campaigns page with selected leads
    navigate('/campaigns', { state: { selectedLeads: selectedLeads, openWizard: true } });
  };

  const getEmailOutreachStatusColor = (status: string) => {
    const colors: Record<string, string> = {
      new: 'bg-green-100 text-green-800',        // Fresh leads - Green
      pending: 'bg-amber-100 text-amber-800',    // Waiting for email - Amber/Yellow
      sent: 'bg-blue-100 text-blue-800',         // Email delivered - Blue
    };
    return colors[status] || 'bg-gray-100 text-gray-800';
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

  const getPriorityColor = (priority: string) => {
    const colors: Record<string, string> = {
      low: 'text-gray-600',
      medium: 'text-blue-600',
      high: 'text-orange-600',
      urgent: 'text-red-600 font-semibold',
    };
    return colors[priority] || 'text-gray-600';
  };

  return (
    <DashboardLayout>
      <div className="space-y-6">
        {/* Header */}
        <div className="flex justify-between items-center">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">Leads</h1>
            <p className="mt-2 text-gray-600">
              Manage and track all your leads
            </p>
          </div>
          <div className="flex space-x-3">
            <div className="relative">
              <Button
                variant="outline"
                onClick={() => setShowImportModal(true)}
                disabled={!organizationId}
              >
                <Upload className="h-4 w-4 mr-2" />
                Import
              </Button>
            </div>
            <div className="relative export-menu-container">
              <Button
                variant="outline"
                onClick={() => setShowExportMenu(!showExportMenu)}
                disabled={exporting || !organizationId}
              >
                <Download className="h-4 w-4 mr-2" />
                {exporting ? 'Exporting...' : 'Export'}
              </Button>
              {showExportMenu && (
                <div className="absolute right-0 mt-2 w-48 bg-white rounded-md shadow-lg z-10 border border-gray-200">
                  <button
                    onClick={() => handleExport('csv')}
                    disabled={exporting}
                    className="block w-full text-left px-4 py-2 text-sm text-gray-700 hover:bg-gray-100 disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    <FileSpreadsheet className="h-4 w-4 inline mr-2" />
                    Export as CSV
                  </button>
                  <button
                    onClick={() => handleExport('excel')}
                    disabled={exporting}
                    className="block w-full text-left px-4 py-2 text-sm text-gray-700 hover:bg-gray-100 disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    <FileSpreadsheet className="h-4 w-4 inline mr-2" />
                    Export as Excel
                  </button>
                </div>
              )}
            </div>
            <Button onClick={() => navigate('/leads/new')}>
              Add New Lead
            </Button>
          </div>
        </div>

        {/* Filters */}
        <Card className="p-4">
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <div className="md:col-span-2">
              <Input
                type="text"
                placeholder="Search leads by name, email, or company..."
                value={search}
                onChange={(e) => {
                  setSearch(e.target.value);
                  setPage(1);
                }}
              />
            </div>
            
            <div>
              <select
                value={statusFilter}
                onChange={(e) => {
                  setStatusFilter(e.target.value);
                  setPage(1);
                }}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              >
                <option value="">All Statuses</option>
                <option value="new">New</option>
                <option value="pending">Pending</option>
                <option value="sent">Sent</option>
              </select>
            </div>

            <div>
              <select
                value={priorityFilter}
                onChange={(e) => {
                  setPriorityFilter(e.target.value);
                  setPage(1);
                }}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              >
                <option value="">All Priorities</option>
                <option value="low">Low</option>
                <option value="medium">Medium</option>
                <option value="high">High</option>
                <option value="urgent">Urgent</option>
              </select>
            </div>
          </div>
        </Card>

        {/* Bulk Actions */}
        {selectedLeads.length > 0 && (
          <div className="bg-blue-50 border border-blue-200 rounded-md p-4">
            <div className="flex items-center justify-between">
              <span className="text-sm text-blue-700">
                {selectedLeads.length} lead{selectedLeads.length > 1 ? 's' : ''} selected
              </span>
              <div className="flex space-x-2">
                <Button size="sm" variant="outline" onClick={() => setSelectedLeads([])}>
                  Clear Selection
                </Button>
                <Button size="sm" variant="outline" onClick={handleBulkAssign}>
                  Bulk Assign
                </Button>
                <Button size="sm" variant="outline" onClick={handleBulkStatusChange}>
                  Change Status
                </Button>
                <Button size="sm" onClick={handleBulkSendEmail}>
                  Send Email
                </Button>
              </div>
            </div>
          </div>
        )}

        {/* Leads Table */}
        <Card>
          {loading ? (
            <div className="p-12 text-center">
              <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary mx-auto"></div>
              <p className="mt-4 text-gray-600">Loading leads...</p>
            </div>
          ) : error ? (
            <div className="p-12 text-center">
              <p className="text-red-600">{error}</p>
              <Button className="mt-4" onClick={fetchLeads}>
                Retry
              </Button>
            </div>
          ) : leads.length === 0 ? (
            <div className="p-12 text-center">
              <p className="text-gray-600">No leads found</p>
              <Button className="mt-4" onClick={() => navigate('/leads/new')}>
                Add Your First Lead
              </Button>
            </div>
          ) : (
            <>
              <div className="overflow-x-auto">
                <table className="w-full">
                  <thead className="bg-gray-50 border-b">
                    <tr>
                      <th className="px-6 py-3 text-left">
                        <input
                          type="checkbox"
                          checked={selectedLeads.length === leads.length}
                          onChange={toggleSelectAll}
                          className="rounded"
                        />
                      </th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        Name
                      </th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        Email
                      </th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        Phone
                      </th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        Address
                      </th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        Status
                      </th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        Priority
                      </th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        Score
                      </th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        Created
                      </th>
                      <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
                        Actions
                      </th>
                    </tr>
                  </thead>
                  <tbody className="bg-white divide-y divide-gray-200">
                    {leads.map((lead) => (
                      <tr key={lead.id} className="hover:bg-gray-50">
                        <td className="px-6 py-4">
                          <input
                            type="checkbox"
                            checked={selectedLeads.includes(lead.id)}
                            onChange={() => toggleSelectLead(lead.id)}
                            className="rounded"
                          />
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap">
                          <div className="text-sm font-medium text-gray-900">
                            {lead.first_name} {lead.last_name}
                          </div>
                          <div className="text-sm text-gray-500">{lead.job_title}</div>
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                          {lead.email}
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                          {lead.phone || '-'}
                        </td>
                        <td className="px-6 py-4 text-sm text-gray-900 max-w-xs">
                          <div className="truncate" title={lead.address || 'No address'}>
                            {lead.address || '-'}
                          </div>
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap">
                          <span className={`px-2 py-1 inline-flex text-xs leading-5 font-semibold rounded-full ${getEmailOutreachStatusColor(lead.email_outreach_status)}`}>
                            {lead.email_outreach_status}
                          </span>
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap text-sm">
                          <span className={`capitalize ${getPriorityColor(lead.priority)}`}>
                            {lead.priority}
                          </span>
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap">
                          <div className="flex items-center">
                            <div className="text-sm font-medium text-gray-900">{lead.lead_score}</div>
                            <div className="ml-2 w-16 bg-gray-200 rounded-full h-2">
                              <div
                                className="bg-blue-600 h-2 rounded-full"
                                style={{ width: `${lead.lead_score}%` }}
                              ></div>
                            </div>
                          </div>
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                          {new Date(lead.created_at).toLocaleDateString()}
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                          <button
                            onClick={() => handleViewLead(lead.id)}
                            className="text-blue-600 hover:text-blue-900 mr-3"
                          >
                            View
                          </button>
                          <button
                            onClick={() => handleEditLead(lead.id)}
                            className="text-indigo-600 hover:text-indigo-900 mr-3"
                          >
                            Edit
                          </button>
                          <button
                            onClick={() => handleSendEmail(lead.id)}
                            className="text-green-600 hover:text-green-900 mr-3"
                          >
                            Email
                          </button>
                          <button
                            onClick={() => handleDelete(lead.id)}
                            className="text-red-600 hover:text-red-900"
                          >
                            Delete
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              {/* Pagination */}
              <div className="bg-white px-4 py-3 flex items-center justify-between border-t border-gray-200 sm:px-6">
                <div className="flex-1 flex justify-between sm:hidden">
                  <Button
                    variant="outline"
                    onClick={() => setPage(p => Math.max(1, p - 1))}
                    disabled={page === 1}
                  >
                    Previous
                  </Button>
                  <Button
                    variant="outline"
                    onClick={() => setPage(p => Math.min(pages, p + 1))}
                    disabled={page === pages}
                  >
                    Next
                  </Button>
                </div>
                <div className="hidden sm:flex-1 sm:flex sm:items-center sm:justify-between">
                  <div>
                    <p className="text-sm text-gray-700">
                      Showing <span className="font-medium">{(page - 1) * limit + 1}</span> to{' '}
                      <span className="font-medium">{Math.min(page * limit, total)}</span> of{' '}
                      <span className="font-medium">{total}</span> results
                    </p>
                  </div>
                  <div>
                    <nav className="relative z-0 inline-flex rounded-md shadow-sm -space-x-px" aria-label="Pagination">
                      <Button
                        variant="outline"
                        onClick={() => setPage(p => Math.max(1, p - 1))}
                        disabled={page === 1}
                        className="rounded-r-none"
                      >
                        Previous
                      </Button>
                      <span className="relative inline-flex items-center px-4 py-2 border border-gray-300 bg-white text-sm font-medium text-gray-700">
                        Page {page} of {pages}
                      </span>
                      <Button
                        variant="outline"
                        onClick={() => setPage(p => Math.min(pages, p + 1))}
                        disabled={page === pages}
                        className="rounded-l-none"
                      >
                        Next
                      </Button>
                    </nav>
                  </div>
                </div>
              </div>
            </>
          )}
        </Card>
      </div>

      {/* Import Modal */}
      {organizationId && (
        <LeadImportModal
          isOpen={showImportModal}
          onClose={() => setShowImportModal(false)}
          organizationId={organizationId}
          onImportComplete={() => {
            setShowImportModal(false);
            fetchLeads();
          }}
        />
      )}

      {/* Lead Detail/Edit Modal */}
      {showLeadModal && selectedLeadId && (
        <LeadDetailModal
          leadId={selectedLeadId}
          onClose={handleCloseModal}
          onUpdate={fetchLeads}
          initialEditMode={modalEditMode}
        />
      )}

      {/* Send Email Modal */}
      {showEmailModal && (
        <SendEmailModal
          leadIds={emailLeadIds}
          onClose={() => {
            setShowEmailModal(false);
            setEmailLeadIds([]);
          }}
          onSuccess={() => {
            fetchLeads();
            setSelectedLeads([]);
          }}
        />
      )}
    </DashboardLayout>
  );
};

export default Leads;

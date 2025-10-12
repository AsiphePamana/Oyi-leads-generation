import React, { useState, useEffect } from 'react';
import { leadService, leadSourceService } from '../../services/leadService';

const LeadList = ({ onEditLead, onViewLead }) => {
  const [leads, setLeads] = useState([]);
  const [leadSources, setLeadSources] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [selectedLeads, setSelectedLeads] = useState([]);
  
  // Pagination
  const [currentPage, setCurrentPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [totalLeads, setTotalLeads] = useState(0);
  const [pageSize, setPageSize] = useState(25);
  
  // Filters
  const [filters, setFilters] = useState({
    search: '',
    status: [],
    priority: [],
    source_id: '',
    is_qualified: '',
    min_score: '',
    max_score: ''
  });
  
  // Sorting
  const [sortBy, setSortBy] = useState('created_at');
  const [sortOrder, setSortOrder] = useState('desc');

  // Status and priority options
  const statusOptions = [
    { value: 'new', label: 'New' },
    { value: 'contacted', label: 'Contacted' },
    { value: 'qualified', label: 'Qualified' },
    { value: 'proposal', label: 'Proposal' },
    { value: 'negotiation', label: 'Negotiation' },
    { value: 'closed_won', label: 'Closed Won' },
    { value: 'closed_lost', label: 'Closed Lost' },
    { value: 'nurturing', label: 'Nurturing' },
    { value: 'unqualified', label: 'Unqualified' }
  ];

  const priorityOptions = [
    { value: 'low', label: 'Low' },
    { value: 'medium', label: 'Medium' },
    { value: 'high', label: 'High' },
    { value: 'urgent', label: 'Urgent' }
  ];

  useEffect(() => {
    loadLeads();
    loadLeadSources();
  }, [currentPage, pageSize, sortBy, sortOrder, filters]);

  const loadLeads = async () => {
    try {
      setLoading(true);
      const params = {
        skip: (currentPage - 1) * pageSize,
        limit: pageSize,
        sort_by: sortBy,
        sort_order: sortOrder,
        ...filters
      };

      // Remove empty filters
      Object.keys(params).forEach(key => {
        if (params[key] === '' || (Array.isArray(params[key]) && params[key].length === 0)) {
          delete params[key];
        }
      });

      const response = await leadService.getLeads(params);
      setLeads(response.leads);
      setTotalPages(response.pages);
      setTotalLeads(response.total);
    } catch (err) {
      setError(err.message || 'Failed to load leads');
    } finally {
      setLoading(false);
    }
  };

  const loadLeadSources = async () => {
    try {
      const sources = await leadSourceService.getLeadSources();
      setLeadSources(sources);
    } catch (err) {
      console.error('Failed to load lead sources:', err);
    }
  };

  const handleFilterChange = (name, value) => {
    setFilters(prev => ({
      ...prev,
      [name]: value
    }));
    setCurrentPage(1); // Reset to first page when filtering
  };

  const handleSort = (field) => {
    if (sortBy === field) {
      setSortOrder(sortOrder === 'asc' ? 'desc' : 'asc');
    } else {
      setSortBy(field);
      setSortOrder('asc');
    }
    setCurrentPage(1);
  };

  const handleSelectLead = (leadId) => {
    setSelectedLeads(prev => {
      if (prev.includes(leadId)) {
        return prev.filter(id => id !== leadId);
      } else {
        return [...prev, leadId];
      }
    });
  };

  const handleSelectAll = () => {
    if (selectedLeads.length === leads.length) {
      setSelectedLeads([]);
    } else {
      setSelectedLeads(leads.map(lead => lead.id));
    }
  };

  const handleBulkUpdate = async (updateData) => {
    if (selectedLeads.length === 0) return;

    try {
      setLoading(true);
      await leadService.bulkUpdateLeads(selectedLeads, updateData);
      setSelectedLeads([]);
      loadLeads(); // Reload the list
    } catch (err) {
      setError(err.message || 'Failed to update leads');
    } finally {
      setLoading(false);
    }
  };

  const handleDeleteLead = async (leadId) => {
    if (!window.confirm('Are you sure you want to delete this lead?')) {
      return;
    }

    try {
      await leadService.deleteLead(leadId);
      loadLeads(); // Reload the list
    } catch (err) {
      setError(err.message || 'Failed to delete lead');
    }
  };

  const getStatusBadgeClass = (status) => {
    const statusClasses = {
      'new': 'badge-blue',
      'contacted': 'badge-yellow',
      'qualified': 'badge-green',
      'proposal': 'badge-purple',
      'negotiation': 'badge-orange',
      'closed_won': 'badge-green',
      'closed_lost': 'badge-red',
      'nurturing': 'badge-blue',
      'unqualified': 'badge-gray'
    };
    return `badge ${statusClasses[status] || 'badge-gray'}`;
  };

  const getPriorityBadgeClass = (priority) => {
    const priorityClasses = {
      'low': 'badge-gray',
      'medium': 'badge-blue',
      'high': 'badge-orange',
      'urgent': 'badge-red'
    };
    return `badge ${priorityClasses[priority] || 'badge-gray'}`;
  };

  const formatDate = (dateString) => {
    if (!dateString) return '-';
    return new Date(dateString).toLocaleDateString();
  };

  const formatCurrency = (amount) => {
    if (!amount) return '-';
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD'
    }).format(amount);
  };

  return (
    <div className="lead-list">
      <div className="list-header">
        <h2>Leads ({totalLeads})</h2>
        
        {/* Bulk Actions */}
        {selectedLeads.length > 0 && (
          <div className="bulk-actions">
            <span>{selectedLeads.length} selected</span>
            <select
              onChange={(e) => {
                if (e.target.value) {
                  handleBulkUpdate({ status: e.target.value });
                  e.target.value = '';
                }
              }}
            >
              <option value="">Change Status</option>
              {statusOptions.map(option => (
                <option key={option.value} value={option.value}>{option.label}</option>
              ))}
            </select>
            <select
              onChange={(e) => {
                if (e.target.value) {
                  handleBulkUpdate({ priority: e.target.value });
                  e.target.value = '';
                }
              }}
            >
              <option value="">Change Priority</option>
              {priorityOptions.map(option => (
                <option key={option.value} value={option.value}>{option.label}</option>
              ))}
            </select>
          </div>
        )}
      </div>

      {/* Filters */}
      <div className="filters">
        <div className="filter-row">
          <input
            type="text"
            placeholder="Search leads..."
            value={filters.search}
            onChange={(e) => handleFilterChange('search', e.target.value)}
            className="form-input search-input"
          />
          
          <select
            value={filters.source_id}
            onChange={(e) => handleFilterChange('source_id', e.target.value)}
            className="form-input"
          >
            <option value="">All Sources</option>
            {leadSources.map(source => (
              <option key={source.id} value={source.id}>{source.name}</option>
            ))}
          </select>

          <select
            value={filters.is_qualified}
            onChange={(e) => handleFilterChange('is_qualified', e.target.value)}
            className="form-input"
          >
            <option value="">All Leads</option>
            <option value="true">Qualified Only</option>
            <option value="false">Unqualified Only</option>
          </select>

          <input
            type="number"
            placeholder="Min Score"
            value={filters.min_score}
            onChange={(e) => handleFilterChange('min_score', e.target.value)}
            className="form-input score-input"
            min="0"
            max="100"
          />

          <input
            type="number"
            placeholder="Max Score"
            value={filters.max_score}
            onChange={(e) => handleFilterChange('max_score', e.target.value)}
            className="form-input score-input"
            min="0"
            max="100"
          />
        </div>
      </div>

      {error && (
        <div className="alert alert-error">
          {error}
        </div>
      )}

      {loading ? (
        <div className="loading-container">
          <div className="spinner"></div>
          <span>Loading leads...</span>
        </div>
      ) : (
        <>
          {/* Leads Table */}
          <div className="table-container">
            <table className="leads-table">
              <thead>
                <tr>
                  <th>
                    <input
                      type="checkbox"
                      checked={selectedLeads.length === leads.length && leads.length > 0}
                      onChange={handleSelectAll}
                    />
                  </th>
                  <th onClick={() => handleSort('first_name')} className="sortable">
                    Name {sortBy === 'first_name' && (sortOrder === 'asc' ? '↑' : '↓')}
                  </th>
                  <th onClick={() => handleSort('email')} className="sortable">
                    Email {sortBy === 'email' && (sortOrder === 'asc' ? '↑' : '↓')}
                  </th>
                  <th>Company</th>
                  <th onClick={() => handleSort('status')} className="sortable">
                    Status {sortBy === 'status' && (sortOrder === 'asc' ? '↑' : '↓')}
                  </th>
                  <th onClick={() => handleSort('priority')} className="sortable">
                    Priority {sortBy === 'priority' && (sortOrder === 'asc' ? '↑' : '↓')}
                  </th>
                  <th onClick={() => handleSort('lead_score')} className="sortable">
                    Score {sortBy === 'lead_score' && (sortOrder === 'asc' ? '↑' : '↓')}
                  </th>
                  <th>Value</th>
                  <th onClick={() => handleSort('created_at')} className="sortable">
                    Created {sortBy === 'created_at' && (sortOrder === 'asc' ? '↑' : '↓')}
                  </th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {leads.map(lead => (
                  <tr key={lead.id} className={selectedLeads.includes(lead.id) ? 'selected' : ''}>
                    <td>
                      <input
                        type="checkbox"
                        checked={selectedLeads.includes(lead.id)}
                        onChange={() => handleSelectLead(lead.id)}
                      />
                    </td>
                    <td>
                      <div className="lead-name">
                        <strong>{lead.full_name}</strong>
                        {lead.is_qualified && <span className="qualified-badge">✓</span>}
                        {lead.is_hot_lead && <span className="hot-badge">🔥</span>}
                      </div>
                    </td>
                    <td>
                      <a href={`mailto:${lead.email}`} className="email-link">
                        {lead.email}
                      </a>
                    </td>
                    <td>{lead.company || '-'}</td>
                    <td>
                      <span className={getStatusBadgeClass(lead.status)}>
                        {statusOptions.find(s => s.value === lead.status)?.label || lead.status}
                      </span>
                    </td>
                    <td>
                      <span className={getPriorityBadgeClass(lead.priority)}>
                        {priorityOptions.find(p => p.value === lead.priority)?.label || lead.priority}
                      </span>
                    </td>
                    <td>
                      <div className="score-container">
                        <span className="score">{lead.lead_score}</span>
                        <div className="score-bar">
                          <div 
                            className="score-fill" 
                            style={{ width: `${lead.lead_score}%` }}
                          ></div>
                        </div>
                      </div>
                    </td>
                    <td>{formatCurrency(lead.estimated_value)}</td>
                    <td>{formatDate(lead.created_at)}</td>
                    <td>
                      <div className="action-buttons">
                        <button
                          onClick={() => onViewLead(lead)}
                          className="btn-icon"
                          title="View Lead"
                        >
                          👁️
                        </button>
                        <button
                          onClick={() => onEditLead(lead)}
                          className="btn-icon"
                          title="Edit Lead"
                        >
                          ✏️
                        </button>
                        <button
                          onClick={() => handleDeleteLead(lead.id)}
                          className="btn-icon btn-danger"
                          title="Delete Lead"
                        >
                          🗑️
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {/* Pagination */}
          {totalPages > 1 && (
            <div className="pagination">
              <div className="pagination-info">
                Showing {(currentPage - 1) * pageSize + 1} to {Math.min(currentPage * pageSize, totalLeads)} of {totalLeads} leads
              </div>
              
              <div className="pagination-controls">
                <button
                  onClick={() => setCurrentPage(prev => Math.max(1, prev - 1))}
                  disabled={currentPage === 1}
                  className="btn btn-outline"
                >
                  Previous
                </button>
                
                <span className="page-numbers">
                  {Array.from({ length: Math.min(5, totalPages) }, (_, i) => {
                    let pageNum;
                    if (totalPages <= 5) {
                      pageNum = i + 1;
                    } else if (currentPage <= 3) {
                      pageNum = i + 1;
                    } else if (currentPage >= totalPages - 2) {
                      pageNum = totalPages - 4 + i;
                    } else {
                      pageNum = currentPage - 2 + i;
                    }
                    
                    return (
                      <button
                        key={pageNum}
                        onClick={() => setCurrentPage(pageNum)}
                        className={`btn ${currentPage === pageNum ? 'btn-active' : 'btn-outline'}`}
                      >
                        {pageNum}
                      </button>
                    );
                  })}
                </span>
                
                <button
                  onClick={() => setCurrentPage(prev => Math.min(totalPages, prev + 1))}
                  disabled={currentPage === totalPages}
                  className="btn btn-outline"
                >
                  Next
                </button>
              </div>
              
              <div className="page-size-selector">
                <label>
                  Show:
                  <select
                    value={pageSize}
                    onChange={(e) => {
                      setPageSize(parseInt(e.target.value));
                      setCurrentPage(1);
                    }}
                    className="form-input"
                  >
                    <option value={10}>10</option>
                    <option value={25}>25</option>
                    <option value={50}>50</option>
                    <option value={100}>100</option>
                  </select>
                </label>
              </div>
            </div>
          )}
        </>
      )}
    </div>
  );
};

export default LeadList;

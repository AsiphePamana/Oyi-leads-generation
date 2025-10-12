import React, { useState, useEffect } from 'react';
import LeadForm from '../components/leads/LeadForm';
import LeadList from '../components/leads/LeadList';
import LeadDetails from '../components/leads/LeadDetails';
import ImportLeads from '../components/leads/ImportLeads';
import { leadService } from '../services/leadService';

const Leads = () => {
  const [currentView, setCurrentView] = useState('list'); // 'list', 'form', 'details', 'import'
  const [selectedLead, setSelectedLead] = useState(null);
  const [organizations, setOrganizations] = useState([]);
  const [leadStats, setLeadStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    loadInitialData();
  }, []);

  const loadInitialData = async () => {
    try {
      setLoading(true);
      
      // Load organizations (you'll need to implement this service)
      // For now, we'll use a mock organization
      const mockOrganizations = [
        { id: 1, name: 'Test Company' }
      ];
      setOrganizations(mockOrganizations);
      
      // Load lead statistics
      const stats = await leadService.getLeadStats();
      setLeadStats(stats);
      
    } catch (err) {
      setError(err.message || 'Failed to load data');
    } finally {
      setLoading(false);
    }
  };

  const handleAddLead = () => {
    setSelectedLead(null);
    setCurrentView('form');
  };

  const handleImportLeads = () => {
    setCurrentView('import');
  };

  const handleEditLead = (lead) => {
    setSelectedLead(lead);
    setCurrentView('form');
  };

  const handleViewLead = (lead) => {
    setSelectedLead(lead);
    setCurrentView('details');
  };

  const handleSaveLead = (savedLead) => {
    setCurrentView('list');
    setSelectedLead(null);
    // Optionally show success message
    console.log('Lead saved:', savedLead);
  };

  const handleCancel = () => {
    setCurrentView('list');
    setSelectedLead(null);
  };

  const handleCloseDetails = () => {
    setCurrentView('list');
    setSelectedLead(null);
  };

  const handleImportComplete = (importResult) => {
    setCurrentView('list');
    // Optionally show success message or refresh data
    console.log('Import completed:', importResult);
    // Reload lead stats to reflect new imports
    loadInitialData();
  };

  if (loading) {
    return (
      <div className="leads-page loading">
        <div className="spinner"></div>
        <span>Loading leads...</span>
      </div>
    );
  }

  return (
    <div className="leads-page">
      {error && (
        <div className="alert alert-error">
          {error}
        </div>
      )}

      {currentView === 'list' && (
        <>
          {/* Page Header */}
          <div className="page-header">
            <div className="header-content">
              <h1>Lead Management</h1>
              <div className="header-actions">
                <button onClick={handleImportLeads} className="btn btn-outline">
                  Import Leads
                </button>
                <button onClick={handleAddLead} className="btn">
                  Add New Lead
                </button>
              </div>
            </div>
            
            {/* Lead Statistics */}
            {leadStats && (
              <div className="stats-grid">
                <div className="stat-card">
                  <div className="stat-value">{leadStats.total_leads}</div>
                  <div className="stat-label">Total Leads</div>
                </div>
                <div className="stat-card">
                  <div className="stat-value">{leadStats.new_leads}</div>
                  <div className="stat-label">New Leads</div>
                </div>
                <div className="stat-card">
                  <div className="stat-value">{leadStats.qualified_leads}</div>
                  <div className="stat-label">Qualified</div>
                </div>
                <div className="stat-card">
                  <div className="stat-value">{leadStats.hot_leads}</div>
                  <div className="stat-label">Hot Leads</div>
                </div>
                <div className="stat-card">
                  <div className="stat-value">{leadStats.leads_this_month}</div>
                  <div className="stat-label">This Month</div>
                </div>
                <div className="stat-card">
                  <div className="stat-value">{leadStats.conversion_rate}%</div>
                  <div className="stat-label">Conversion Rate</div>
                </div>
                <div className="stat-card">
                  <div className="stat-value">{leadStats.average_lead_score}</div>
                  <div className="stat-label">Avg Score</div>
                </div>
                <div className="stat-card">
                  <div className="stat-value">
                    ${leadStats.total_estimated_value?.toLocaleString() || '0'}
                  </div>
                  <div className="stat-label">Total Value</div>
                </div>
              </div>
            )}
          </div>

          {/* Lead List */}
          <LeadList
            onEditLead={handleEditLead}
            onViewLead={handleViewLead}
          />
        </>
      )}

      {currentView === 'form' && (
        <div className="form-container">
          <LeadForm
            lead={selectedLead}
            organizations={organizations}
            onSave={handleSaveLead}
            onCancel={handleCancel}
          />
        </div>
      )}

      {currentView === 'details' && selectedLead && (
        <div className="details-container">
          <LeadDetails
            leadId={selectedLead.id}
            onEdit={handleEditLead}
            onClose={handleCloseDetails}
          />
        </div>
      )}

      {currentView === 'import' && (
        <div className="import-container">
          <ImportLeads
            organizations={organizations}
            onImportComplete={handleImportComplete}
            onCancel={handleCancel}
          />
        </div>
      )}
    </div>
  );
};

export default Leads;

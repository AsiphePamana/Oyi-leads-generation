const API_BASE_URL = 'http://localhost:8000/api/v1';

// Get auth token from localStorage
const getAuthToken = () => {
  return localStorage.getItem('token');
};

// Create headers with auth token
const getAuthHeaders = () => {
  const token = getAuthToken();
  return {
    'Content-Type': 'application/json',
    ...(token && { 'Authorization': `Bearer ${token}` })
  };
};

// Handle API responses
const handleResponse = async (response) => {
  if (!response.ok) {
    const error = await response.text();
    throw new Error(error || `HTTP error! status: ${response.status}`);
  }
  return response.json();
};

// Lead API Service
export const leadService = {
  // Get all leads with filtering and pagination
  async getLeads(params = {}) {
    const queryParams = new URLSearchParams();
    
    // Add pagination params
    if (params.skip) queryParams.append('skip', params.skip);
    if (params.limit) queryParams.append('limit', params.limit);
    if (params.sort_by) queryParams.append('sort_by', params.sort_by);
    if (params.sort_order) queryParams.append('sort_order', params.sort_order);
    
    // Add filter params
    if (params.status && params.status.length > 0) {
      params.status.forEach(status => queryParams.append('status', status));
    }
    if (params.priority && params.priority.length > 0) {
      params.priority.forEach(priority => queryParams.append('priority', priority));
    }
    if (params.assigned_to_user_id) queryParams.append('assigned_to_user_id', params.assigned_to_user_id);
    if (params.team_id) queryParams.append('team_id', params.team_id);
    if (params.source_id) queryParams.append('source_id', params.source_id);
    if (params.is_qualified !== undefined) queryParams.append('is_qualified', params.is_qualified);
    if (params.min_score) queryParams.append('min_score', params.min_score);
    if (params.max_score) queryParams.append('max_score', params.max_score);
    if (params.search) queryParams.append('search', params.search);
    
    const url = `${API_BASE_URL}/leads/?${queryParams.toString()}`;
    
    const response = await fetch(url, {
      method: 'GET',
      headers: getAuthHeaders()
    });
    
    return handleResponse(response);
  },

  // Get a single lead by ID
  async getLead(leadId) {
    const response = await fetch(`${API_BASE_URL}/leads/${leadId}`, {
      method: 'GET',
      headers: getAuthHeaders()
    });
    
    return handleResponse(response);
  },

  // Create a new lead
  async createLead(leadData) {
    const response = await fetch(`${API_BASE_URL}/leads/`, {
      method: 'POST',
      headers: getAuthHeaders(),
      body: JSON.stringify(leadData)
    });
    
    return handleResponse(response);
  },

  // Update an existing lead
  async updateLead(leadId, leadData) {
    const response = await fetch(`${API_BASE_URL}/leads/${leadId}`, {
      method: 'PUT',
      headers: getAuthHeaders(),
      body: JSON.stringify(leadData)
    });
    
    return handleResponse(response);
  },

  // Delete a lead
  async deleteLead(leadId) {
    const response = await fetch(`${API_BASE_URL}/leads/${leadId}`, {
      method: 'DELETE',
      headers: getAuthHeaders()
    });
    
    if (!response.ok) {
      const error = await response.text();
      throw new Error(error || `HTTP error! status: ${response.status}`);
    }
    
    return true;
  },

  // Get lead statistics
  async getLeadStats(organizationId = null) {
    const url = organizationId 
      ? `${API_BASE_URL}/leads/stats?organization_id=${organizationId}`
      : `${API_BASE_URL}/leads/stats`;
      
    const response = await fetch(url, {
      method: 'GET',
      headers: getAuthHeaders()
    });
    
    return handleResponse(response);
  },

  // Bulk update leads
  async bulkUpdateLeads(leadIds, updateData) {
    const response = await fetch(`${API_BASE_URL}/leads/bulk-update`, {
      method: 'POST',
      headers: getAuthHeaders(),
      body: JSON.stringify({
        lead_ids: leadIds,
        ...updateData
      })
    });
    
    return handleResponse(response);
  }
};

// Lead Sources API Service
export const leadSourceService = {
  // Get all lead sources
  async getLeadSources(organizationId = null) {
    const url = organizationId 
      ? `${API_BASE_URL}/lead-sources/?organization_id=${organizationId}`
      : `${API_BASE_URL}/lead-sources/`;
      
    const response = await fetch(url, {
      method: 'GET',
      headers: getAuthHeaders()
    });
    
    return handleResponse(response);
  },

  // Get lead source statistics
  async getLeadSourceStats(organizationId = null) {
    const url = organizationId 
      ? `${API_BASE_URL}/lead-sources/stats?organization_id=${organizationId}`
      : `${API_BASE_URL}/lead-sources/stats`;
      
    const response = await fetch(url, {
      method: 'GET',
      headers: getAuthHeaders()
    });
    
    return handleResponse(response);
  },

  // Create a new lead source
  async createLeadSource(sourceData) {
    const response = await fetch(`${API_BASE_URL}/lead-sources/`, {
      method: 'POST',
      headers: getAuthHeaders(),
      body: JSON.stringify(sourceData)
    });
    
    return handleResponse(response);
  }
};

// Lead Notes API Service
export const leadNotesService = {
  // Get notes for a lead
  async getLeadNotes(leadId, params = {}) {
    const queryParams = new URLSearchParams();
    if (params.note_type) queryParams.append('note_type', params.note_type);
    if (params.is_important !== undefined) queryParams.append('is_important', params.is_important);
    if (params.skip) queryParams.append('skip', params.skip);
    if (params.limit) queryParams.append('limit', params.limit);
    
    const url = `${API_BASE_URL}/lead-notes/lead/${leadId}?${queryParams.toString()}`;
    
    const response = await fetch(url, {
      method: 'GET',
      headers: getAuthHeaders()
    });
    
    return handleResponse(response);
  },

  // Create a new note
  async createLeadNote(noteData) {
    const response = await fetch(`${API_BASE_URL}/lead-notes/`, {
      method: 'POST',
      headers: getAuthHeaders(),
      body: JSON.stringify(noteData)
    });
    
    return handleResponse(response);
  },

  // Get activities for a lead
  async getLeadActivities(leadId, params = {}) {
    const queryParams = new URLSearchParams();
    if (params.activity_type) queryParams.append('activity_type', params.activity_type);
    if (params.is_system_generated !== undefined) queryParams.append('is_system_generated', params.is_system_generated);
    if (params.skip) queryParams.append('skip', params.skip);
    if (params.limit) queryParams.append('limit', params.limit);
    
    const url = `${API_BASE_URL}/lead-notes/activities/lead/${leadId}?${queryParams.toString()}`;
    
    const response = await fetch(url, {
      method: 'GET',
      headers: getAuthHeaders()
    });
    
    return handleResponse(response);
  },

  // Get activity summary
  async getActivitySummary(organizationId = null) {
    const url = organizationId 
      ? `${API_BASE_URL}/lead-notes/activities/summary?organization_id=${organizationId}`
      : `${API_BASE_URL}/lead-notes/activities/summary`;
      
    const response = await fetch(url, {
      method: 'GET',
      headers: getAuthHeaders()
    });
    
    return handleResponse(response);
  }
};

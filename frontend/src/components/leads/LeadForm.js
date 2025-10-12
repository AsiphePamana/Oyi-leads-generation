import React, { useState, useEffect } from 'react';
import { leadService, leadSourceService } from '../../services/leadService';

const LeadForm = ({ lead = null, onSave, onCancel, organizations = [] }) => {
  const [formData, setFormData] = useState({
    first_name: '',
    last_name: '',
    email: '',
    phone: '',
    company: '',
    job_title: '',
    status: 'new',
    priority: 'medium',
    estimated_value: '',
    source_id: '',
    organization_id: '',
    team_id: '',
    assigned_to_user_id: '',
    is_qualified: false,
    qualification_notes: '',
    preferred_contact_method: '',
    timezone: '',
    best_contact_time: '',
    lead_score: 0,
    next_follow_up_at: '',
    website: '',
    linkedin_profile: '',
    notes: '',
    tags: ''
  });

  const [leadSources, setLeadSources] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [validationErrors, setValidationErrors] = useState({});

  // Lead status options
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

  // Priority options
  const priorityOptions = [
    { value: 'low', label: 'Low' },
    { value: 'medium', label: 'Medium' },
    { value: 'high', label: 'High' },
    { value: 'urgent', label: 'Urgent' }
  ];

  // Contact method options
  const contactMethodOptions = [
    { value: 'email', label: 'Email' },
    { value: 'phone', label: 'Phone' },
    { value: 'linkedin', label: 'LinkedIn' },
    { value: 'in_person', label: 'In Person' },
    { value: 'video_call', label: 'Video Call' }
  ];

  useEffect(() => {
    // If editing, populate form with lead data
    if (lead) {
      setFormData({
        first_name: lead.first_name || '',
        last_name: lead.last_name || '',
        email: lead.email || '',
        phone: lead.phone || '',
        company: lead.company || '',
        job_title: lead.job_title || '',
        status: lead.status || 'new',
        priority: lead.priority || 'medium',
        estimated_value: lead.estimated_value || '',
        source_id: lead.source_id || '',
        organization_id: lead.organization_id || '',
        team_id: lead.team_id || '',
        assigned_to_user_id: lead.assigned_to_user_id || '',
        is_qualified: lead.is_qualified || false,
        qualification_notes: lead.qualification_notes || '',
        preferred_contact_method: lead.preferred_contact_method || '',
        timezone: lead.timezone || '',
        best_contact_time: lead.best_contact_time || '',
        lead_score: lead.lead_score || 0,
        next_follow_up_at: lead.next_follow_up_at ? lead.next_follow_up_at.split('T')[0] : '',
        website: lead.website || '',
        linkedin_profile: lead.linkedin_profile || '',
        notes: lead.notes || '',
        tags: lead.tags || ''
      });
    } else if (organizations.length > 0) {
      // For new leads, set default organization
      setFormData(prev => ({
        ...prev,
        organization_id: organizations[0].id
      }));
    }
  }, [lead, organizations]);

  useEffect(() => {
    // Load lead sources when organization changes
    if (formData.organization_id) {
      loadLeadSources(formData.organization_id);
    }
  }, [formData.organization_id]);

  const loadLeadSources = async (organizationId) => {
    try {
      const sources = await leadSourceService.getLeadSources(organizationId);
      setLeadSources(sources);
    } catch (err) {
      console.error('Failed to load lead sources:', err);
    }
  };

  const handleInputChange = (e) => {
    const { name, value, type, checked } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : value
    }));

    // Clear validation error for this field
    if (validationErrors[name]) {
      setValidationErrors(prev => ({
        ...prev,
        [name]: ''
      }));
    }
  };

  const validateForm = () => {
    const errors = {};

    // Required fields
    if (!formData.first_name.trim()) {
      errors.first_name = 'First name is required';
    }
    if (!formData.last_name.trim()) {
      errors.last_name = 'Last name is required';
    }
    if (!formData.email.trim()) {
      errors.email = 'Email is required';
    } else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(formData.email)) {
      errors.email = 'Please enter a valid email address';
    }
    if (!formData.organization_id) {
      errors.organization_id = 'Organization is required';
    }

    // Optional validations
    if (formData.phone && !/^[\+]?[1-9][\d]{0,15}$/.test(formData.phone.replace(/[\s\-\(\)]/g, ''))) {
      errors.phone = 'Please enter a valid phone number';
    }
    if (formData.website && !/^https?:\/\/.+/.test(formData.website)) {
      errors.website = 'Please enter a valid URL (starting with http:// or https://)';
    }
    if (formData.linkedin_profile && !/^https?:\/\/(www\.)?linkedin\.com\//.test(formData.linkedin_profile)) {
      errors.linkedin_profile = 'Please enter a valid LinkedIn URL';
    }
    if (formData.estimated_value && (isNaN(formData.estimated_value) || parseFloat(formData.estimated_value) < 0)) {
      errors.estimated_value = 'Please enter a valid positive number';
    }
    if (formData.lead_score && (isNaN(formData.lead_score) || formData.lead_score < 0 || formData.lead_score > 100)) {
      errors.lead_score = 'Lead score must be between 0 and 100';
    }

    setValidationErrors(errors);
    return Object.keys(errors).length === 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!validateForm()) {
      return;
    }

    setLoading(true);
    setError('');

    try {
      // Prepare data for API
      const submitData = {
        ...formData,
        estimated_value: formData.estimated_value ? parseFloat(formData.estimated_value) : null,
        lead_score: parseInt(formData.lead_score) || 0,
        source_id: formData.source_id ? parseInt(formData.source_id) : null,
        team_id: formData.team_id ? parseInt(formData.team_id) : null,
        assigned_to_user_id: formData.assigned_to_user_id ? parseInt(formData.assigned_to_user_id) : null,
        next_follow_up_at: formData.next_follow_up_at || null
      };

      // Remove empty strings
      Object.keys(submitData).forEach(key => {
        if (submitData[key] === '') {
          submitData[key] = null;
        }
      });

      let result;
      if (lead) {
        // Update existing lead
        result = await leadService.updateLead(lead.id, submitData);
      } else {
        // Create new lead
        result = await leadService.createLead(submitData);
      }

      onSave(result);
    } catch (err) {
      setError(err.message || 'Failed to save lead');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="card">
      <h2>{lead ? 'Edit Lead' : 'Add New Lead'}</h2>
      
      {error && (
        <div className="alert alert-error">
          {error}
        </div>
      )}

      <form onSubmit={handleSubmit}>
        {/* Basic Information */}
        <div className="form-section">
          <h3>Basic Information</h3>
          
          <div className="form-row">
            <div className="form-group">
              <label className="form-label">First Name *</label>
              <input
                type="text"
                name="first_name"
                value={formData.first_name}
                onChange={handleInputChange}
                className={`form-input ${validationErrors.first_name ? 'error' : ''}`}
                required
              />
              {validationErrors.first_name && (
                <div className="error-message">{validationErrors.first_name}</div>
              )}
            </div>

            <div className="form-group">
              <label className="form-label">Last Name *</label>
              <input
                type="text"
                name="last_name"
                value={formData.last_name}
                onChange={handleInputChange}
                className={`form-input ${validationErrors.last_name ? 'error' : ''}`}
                required
              />
              {validationErrors.last_name && (
                <div className="error-message">{validationErrors.last_name}</div>
              )}
            </div>
          </div>

          <div className="form-row">
            <div className="form-group">
              <label className="form-label">Email *</label>
              <input
                type="email"
                name="email"
                value={formData.email}
                onChange={handleInputChange}
                className={`form-input ${validationErrors.email ? 'error' : ''}`}
                required
              />
              {validationErrors.email && (
                <div className="error-message">{validationErrors.email}</div>
              )}
            </div>

            <div className="form-group">
              <label className="form-label">Phone</label>
              <input
                type="tel"
                name="phone"
                value={formData.phone}
                onChange={handleInputChange}
                className={`form-input ${validationErrors.phone ? 'error' : ''}`}
                placeholder="+1 (555) 123-4567"
              />
              {validationErrors.phone && (
                <div className="error-message">{validationErrors.phone}</div>
              )}
            </div>
          </div>

          <div className="form-row">
            <div className="form-group">
              <label className="form-label">Company</label>
              <input
                type="text"
                name="company"
                value={formData.company}
                onChange={handleInputChange}
                className="form-input"
              />
            </div>

            <div className="form-group">
              <label className="form-label">Job Title</label>
              <input
                type="text"
                name="job_title"
                value={formData.job_title}
                onChange={handleInputChange}
                className="form-input"
              />
            </div>
          </div>
        </div>

        {/* Lead Details */}
        <div className="form-section">
          <h3>Lead Details</h3>
          
          <div className="form-row">
            <div className="form-group">
              <label className="form-label">Organization *</label>
              <select
                name="organization_id"
                value={formData.organization_id}
                onChange={handleInputChange}
                className={`form-input ${validationErrors.organization_id ? 'error' : ''}`}
                required
              >
                <option value="">Select Organization</option>
                {organizations.map(org => (
                  <option key={org.id} value={org.id}>{org.name}</option>
                ))}
              </select>
              {validationErrors.organization_id && (
                <div className="error-message">{validationErrors.organization_id}</div>
              )}
            </div>

            <div className="form-group">
              <label className="form-label">Lead Source</label>
              <select
                name="source_id"
                value={formData.source_id}
                onChange={handleInputChange}
                className="form-input"
              >
                <option value="">Select Source</option>
                {leadSources.map(source => (
                  <option key={source.id} value={source.id}>{source.name}</option>
                ))}
              </select>
            </div>
          </div>

          <div className="form-row">
            <div className="form-group">
              <label className="form-label">Status</label>
              <select
                name="status"
                value={formData.status}
                onChange={handleInputChange}
                className="form-input"
              >
                {statusOptions.map(option => (
                  <option key={option.value} value={option.value}>{option.label}</option>
                ))}
              </select>
            </div>

            <div className="form-group">
              <label className="form-label">Priority</label>
              <select
                name="priority"
                value={formData.priority}
                onChange={handleInputChange}
                className="form-input"
              >
                {priorityOptions.map(option => (
                  <option key={option.value} value={option.value}>{option.label}</option>
                ))}
              </select>
            </div>
          </div>

          <div className="form-row">
            <div className="form-group">
              <label className="form-label">Estimated Value ($)</label>
              <input
                type="number"
                name="estimated_value"
                value={formData.estimated_value}
                onChange={handleInputChange}
                className={`form-input ${validationErrors.estimated_value ? 'error' : ''}`}
                min="0"
                step="0.01"
                placeholder="0.00"
              />
              {validationErrors.estimated_value && (
                <div className="error-message">{validationErrors.estimated_value}</div>
              )}
            </div>

            <div className="form-group">
              <label className="form-label">Lead Score (0-100)</label>
              <input
                type="number"
                name="lead_score"
                value={formData.lead_score}
                onChange={handleInputChange}
                className={`form-input ${validationErrors.lead_score ? 'error' : ''}`}
                min="0"
                max="100"
              />
              {validationErrors.lead_score && (
                <div className="error-message">{validationErrors.lead_score}</div>
              )}
            </div>
          </div>
        </div>

        {/* Contact Preferences */}
        <div className="form-section">
          <h3>Contact Preferences</h3>
          
          <div className="form-row">
            <div className="form-group">
              <label className="form-label">Preferred Contact Method</label>
              <select
                name="preferred_contact_method"
                value={formData.preferred_contact_method}
                onChange={handleInputChange}
                className="form-input"
              >
                <option value="">Select Method</option>
                {contactMethodOptions.map(option => (
                  <option key={option.value} value={option.value}>{option.label}</option>
                ))}
              </select>
            </div>

            <div className="form-group">
              <label className="form-label">Best Contact Time</label>
              <input
                type="text"
                name="best_contact_time"
                value={formData.best_contact_time}
                onChange={handleInputChange}
                className="form-input"
                placeholder="e.g., Weekdays 9-5 EST"
              />
            </div>
          </div>

          <div className="form-row">
            <div className="form-group">
              <label className="form-label">Next Follow-up Date</label>
              <input
                type="date"
                name="next_follow_up_at"
                value={formData.next_follow_up_at}
                onChange={handleInputChange}
                className="form-input"
              />
            </div>

            <div className="form-group">
              <label className="form-label">Timezone</label>
              <input
                type="text"
                name="timezone"
                value={formData.timezone}
                onChange={handleInputChange}
                className="form-input"
                placeholder="e.g., EST, PST, UTC"
              />
            </div>
          </div>
        </div>

        {/* Additional Information */}
        <div className="form-section">
          <h3>Additional Information</h3>
          
          <div className="form-row">
            <div className="form-group">
              <label className="form-label">Website</label>
              <input
                type="url"
                name="website"
                value={formData.website}
                onChange={handleInputChange}
                className={`form-input ${validationErrors.website ? 'error' : ''}`}
                placeholder="https://example.com"
              />
              {validationErrors.website && (
                <div className="error-message">{validationErrors.website}</div>
              )}
            </div>

            <div className="form-group">
              <label className="form-label">LinkedIn Profile</label>
              <input
                type="url"
                name="linkedin_profile"
                value={formData.linkedin_profile}
                onChange={handleInputChange}
                className={`form-input ${validationErrors.linkedin_profile ? 'error' : ''}`}
                placeholder="https://linkedin.com/in/username"
              />
              {validationErrors.linkedin_profile && (
                <div className="error-message">{validationErrors.linkedin_profile}</div>
              )}
            </div>
          </div>

          <div className="form-group">
            <label className="form-label">
              <input
                type="checkbox"
                name="is_qualified"
                checked={formData.is_qualified}
                onChange={handleInputChange}
                className="form-checkbox"
              />
              Mark as Qualified Lead
            </label>
          </div>

          {formData.is_qualified && (
            <div className="form-group">
              <label className="form-label">Qualification Notes</label>
              <textarea
                name="qualification_notes"
                value={formData.qualification_notes}
                onChange={handleInputChange}
                className="form-input"
                rows="3"
                placeholder="Why is this lead qualified?"
              />
            </div>
          )}

          <div className="form-group">
            <label className="form-label">Notes</label>
            <textarea
              name="notes"
              value={formData.notes}
              onChange={handleInputChange}
              className="form-input"
              rows="4"
              placeholder="Additional notes about this lead..."
            />
          </div>

          <div className="form-group">
            <label className="form-label">Tags</label>
            <input
              type="text"
              name="tags"
              value={formData.tags}
              onChange={handleInputChange}
              className="form-input"
              placeholder="e.g., hot-lead, enterprise, decision-maker"
            />
          </div>
        </div>

        {/* Form Actions */}
        <div className="form-actions">
          <button
            type="button"
            onClick={onCancel}
            className="btn btn-outline"
            disabled={loading}
          >
            Cancel
          </button>
          <button
            type="submit"
            className="btn"
            disabled={loading}
          >
            {loading ? (
              <>
                <span className="spinner"></span>
                {lead ? 'Updating...' : 'Creating...'}
              </>
            ) : (
              lead ? 'Update Lead' : 'Create Lead'
            )}
          </button>
        </div>
      </form>
    </div>
  );
};

export default LeadForm;

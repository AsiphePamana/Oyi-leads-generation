import React, { useState, useEffect } from 'react';
import { leadService, leadNotesService } from '../../services/leadService';

const LeadDetails = ({ leadId, onEdit, onClose }) => {
  const [lead, setLead] = useState(null);
  const [notes, setNotes] = useState([]);
  const [activities, setActivities] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [activeTab, setActiveTab] = useState('overview');
  
  // New note form
  const [newNote, setNewNote] = useState({
    title: '',
    content: '',
    note_type: 'general',
    contact_method: '',
    contact_duration: '',
    requires_follow_up: false,
    follow_up_date: '',
    is_important: false
  });
  const [addingNote, setAddingNote] = useState(false);

  const noteTypes = [
    { value: 'general', label: 'General' },
    { value: 'call', label: 'Call' },
    { value: 'email', label: 'Email' },
    { value: 'meeting', label: 'Meeting' },
    { value: 'follow_up', label: 'Follow-up' },
    { value: 'qualification', label: 'Qualification' },
    { value: 'proposal', label: 'Proposal' },
    { value: 'objection', label: 'Objection' }
  ];

  const contactMethods = [
    { value: 'phone', label: 'Phone' },
    { value: 'email', label: 'Email' },
    { value: 'in_person', label: 'In Person' },
    { value: 'video_call', label: 'Video Call' },
    { value: 'linkedin', label: 'LinkedIn' }
  ];

  useEffect(() => {
    if (leadId) {
      loadLeadDetails();
    }
  }, [leadId]);

  const loadLeadDetails = async () => {
    try {
      setLoading(true);
      const [leadData, notesData, activitiesData] = await Promise.all([
        leadService.getLead(leadId),
        leadNotesService.getLeadNotes(leadId),
        leadNotesService.getLeadActivities(leadId)
      ]);
      
      setLead(leadData);
      setNotes(notesData);
      setActivities(activitiesData);
    } catch (err) {
      setError(err.message || 'Failed to load lead details');
    } finally {
      setLoading(false);
    }
  };

  const handleAddNote = async (e) => {
    e.preventDefault();
    
    if (!newNote.content.trim()) {
      return;
    }

    try {
      setAddingNote(true);
      const noteData = {
        lead_id: leadId,
        ...newNote,
        contact_duration: newNote.contact_duration ? parseInt(newNote.contact_duration) : null,
        follow_up_date: newNote.follow_up_date || null
      };

      await leadNotesService.createLeadNote(noteData);
      
      // Reset form
      setNewNote({
        title: '',
        content: '',
        note_type: 'general',
        contact_method: '',
        contact_duration: '',
        requires_follow_up: false,
        follow_up_date: '',
        is_important: false
      });
      
      // Reload notes and activities
      const [notesData, activitiesData] = await Promise.all([
        leadNotesService.getLeadNotes(leadId),
        leadNotesService.getLeadActivities(leadId)
      ]);
      setNotes(notesData);
      setActivities(activitiesData);
      
    } catch (err) {
      setError(err.message || 'Failed to add note');
    } finally {
      setAddingNote(false);
    }
  };

  const formatDate = (dateString) => {
    if (!dateString) return '-';
    return new Date(dateString).toLocaleString();
  };

  const formatCurrency = (amount) => {
    if (!amount) return '-';
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD'
    }).format(amount);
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

  if (loading) {
    return (
      <div className="lead-details loading">
        <div className="spinner"></div>
        <span>Loading lead details...</span>
      </div>
    );
  }

  if (error) {
    return (
      <div className="lead-details error">
        <div className="alert alert-error">{error}</div>
        <button onClick={onClose} className="btn">Close</button>
      </div>
    );
  }

  if (!lead) {
    return (
      <div className="lead-details error">
        <div className="alert alert-error">Lead not found</div>
        <button onClick={onClose} className="btn">Close</button>
      </div>
    );
  }

  return (
    <div className="lead-details">
      <div className="lead-header">
        <div className="lead-info">
          <h1>{lead.full_name}</h1>
          <div className="lead-meta">
            <span className={getStatusBadgeClass(lead.status)}>
              {lead.status.replace('_', ' ').toUpperCase()}
            </span>
            <span className={getPriorityBadgeClass(lead.priority)}>
              {lead.priority.toUpperCase()} PRIORITY
            </span>
            {lead.is_qualified && <span className="badge badge-green">QUALIFIED</span>}
            {lead.is_hot_lead && <span className="badge badge-red">HOT LEAD 🔥</span>}
          </div>
        </div>
        
        <div className="lead-actions">
          <button onClick={() => onEdit(lead)} className="btn">
            Edit Lead
          </button>
          <button onClick={onClose} className="btn btn-outline">
            Close
          </button>
        </div>
      </div>

      <div className="lead-tabs">
        <button
          className={`tab ${activeTab === 'overview' ? 'active' : ''}`}
          onClick={() => setActiveTab('overview')}
        >
          Overview
        </button>
        <button
          className={`tab ${activeTab === 'notes' ? 'active' : ''}`}
          onClick={() => setActiveTab('notes')}
        >
          Notes ({notes.length})
        </button>
        <button
          className={`tab ${activeTab === 'activities' ? 'active' : ''}`}
          onClick={() => setActiveTab('activities')}
        >
          Activities ({activities.length})
        </button>
      </div>

      <div className="tab-content">
        {activeTab === 'overview' && (
          <div className="overview-tab">
            <div className="info-grid">
              <div className="info-section">
                <h3>Contact Information</h3>
                <div className="info-item">
                  <label>Email:</label>
                  <span>
                    <a href={`mailto:${lead.email}`}>{lead.email}</a>
                  </span>
                </div>
                <div className="info-item">
                  <label>Phone:</label>
                  <span>{lead.phone || '-'}</span>
                </div>
                <div className="info-item">
                  <label>Company:</label>
                  <span>{lead.company || '-'}</span>
                </div>
                <div className="info-item">
                  <label>Job Title:</label>
                  <span>{lead.job_title || '-'}</span>
                </div>
                <div className="info-item">
                  <label>Website:</label>
                  <span>
                    {lead.website ? (
                      <a href={lead.website} target="_blank" rel="noopener noreferrer">
                        {lead.website}
                      </a>
                    ) : '-'}
                  </span>
                </div>
                <div className="info-item">
                  <label>LinkedIn:</label>
                  <span>
                    {lead.linkedin_profile ? (
                      <a href={lead.linkedin_profile} target="_blank" rel="noopener noreferrer">
                        View Profile
                      </a>
                    ) : '-'}
                  </span>
                </div>
              </div>

              <div className="info-section">
                <h3>Lead Details</h3>
                <div className="info-item">
                  <label>Lead Score:</label>
                  <span>
                    <div className="score-display">
                      {lead.lead_score}/100
                      <div className="score-bar">
                        <div 
                          className="score-fill" 
                          style={{ width: `${lead.lead_score}%` }}
                        ></div>
                      </div>
                    </div>
                  </span>
                </div>
                <div className="info-item">
                  <label>Estimated Value:</label>
                  <span>{formatCurrency(lead.estimated_value)}</span>
                </div>
                <div className="info-item">
                  <label>Source:</label>
                  <span>{lead.source?.name || '-'}</span>
                </div>
                <div className="info-item">
                  <label>Assigned To:</label>
                  <span>{lead.assigned_to?.first_name || 'Unassigned'}</span>
                </div>
                <div className="info-item">
                  <label>Team:</label>
                  <span>{lead.team?.name || 'No Team'}</span>
                </div>
              </div>

              <div className="info-section">
                <h3>Contact Preferences</h3>
                <div className="info-item">
                  <label>Preferred Method:</label>
                  <span>{lead.preferred_contact_method || '-'}</span>
                </div>
                <div className="info-item">
                  <label>Best Time:</label>
                  <span>{lead.best_contact_time || '-'}</span>
                </div>
                <div className="info-item">
                  <label>Timezone:</label>
                  <span>{lead.timezone || '-'}</span>
                </div>
                <div className="info-item">
                  <label>Next Follow-up:</label>
                  <span>{lead.next_follow_up_at ? formatDate(lead.next_follow_up_at) : '-'}</span>
                </div>
              </div>

              <div className="info-section">
                <h3>Timeline</h3>
                <div className="info-item">
                  <label>Created:</label>
                  <span>{formatDate(lead.created_at)}</span>
                </div>
                <div className="info-item">
                  <label>Last Updated:</label>
                  <span>{formatDate(lead.updated_at)}</span>
                </div>
                <div className="info-item">
                  <label>Last Contacted:</label>
                  <span>{lead.last_contacted_at ? formatDate(lead.last_contacted_at) : 'Never'}</span>
                </div>
                <div className="info-item">
                  <label>Days Since Created:</label>
                  <span>{lead.days_since_created} days</span>
                </div>
              </div>
            </div>

            {lead.notes && (
              <div className="notes-section">
                <h3>Notes</h3>
                <div className="notes-content">
                  {lead.notes}
                </div>
              </div>
            )}

            {lead.qualification_notes && (
              <div className="qualification-section">
                <h3>Qualification Notes</h3>
                <div className="qualification-content">
                  {lead.qualification_notes}
                </div>
              </div>
            )}
          </div>
        )}

        {activeTab === 'notes' && (
          <div className="notes-tab">
            <div className="add-note-form">
              <h3>Add New Note</h3>
              <form onSubmit={handleAddNote}>
                <div className="form-row">
                  <div className="form-group">
                    <label className="form-label">Title</label>
                    <input
                      type="text"
                      value={newNote.title}
                      onChange={(e) => setNewNote(prev => ({ ...prev, title: e.target.value }))}
                      className="form-input"
                      placeholder="Note title (optional)"
                    />
                  </div>
                  <div className="form-group">
                    <label className="form-label">Type</label>
                    <select
                      value={newNote.note_type}
                      onChange={(e) => setNewNote(prev => ({ ...prev, note_type: e.target.value }))}
                      className="form-input"
                    >
                      {noteTypes.map(type => (
                        <option key={type.value} value={type.value}>{type.label}</option>
                      ))}
                    </select>
                  </div>
                </div>

                <div className="form-group">
                  <label className="form-label">Content *</label>
                  <textarea
                    value={newNote.content}
                    onChange={(e) => setNewNote(prev => ({ ...prev, content: e.target.value }))}
                    className="form-input"
                    rows="4"
                    placeholder="Enter your note here..."
                    required
                  />
                </div>

                <div className="form-row">
                  <div className="form-group">
                    <label className="form-label">Contact Method</label>
                    <select
                      value={newNote.contact_method}
                      onChange={(e) => setNewNote(prev => ({ ...prev, contact_method: e.target.value }))}
                      className="form-input"
                    >
                      <option value="">Select Method</option>
                      {contactMethods.map(method => (
                        <option key={method.value} value={method.value}>{method.label}</option>
                      ))}
                    </select>
                  </div>
                  <div className="form-group">
                    <label className="form-label">Duration (minutes)</label>
                    <input
                      type="number"
                      value={newNote.contact_duration}
                      onChange={(e) => setNewNote(prev => ({ ...prev, contact_duration: e.target.value }))}
                      className="form-input"
                      min="0"
                    />
                  </div>
                </div>

                <div className="form-row">
                  <div className="form-group">
                    <label className="form-label">
                      <input
                        type="checkbox"
                        checked={newNote.requires_follow_up}
                        onChange={(e) => setNewNote(prev => ({ ...prev, requires_follow_up: e.target.checked }))}
                      />
                      Requires Follow-up
                    </label>
                  </div>
                  <div className="form-group">
                    <label className="form-label">
                      <input
                        type="checkbox"
                        checked={newNote.is_important}
                        onChange={(e) => setNewNote(prev => ({ ...prev, is_important: e.target.checked }))}
                      />
                      Mark as Important
                    </label>
                  </div>
                </div>

                {newNote.requires_follow_up && (
                  <div className="form-group">
                    <label className="form-label">Follow-up Date</label>
                    <input
                      type="date"
                      value={newNote.follow_up_date}
                      onChange={(e) => setNewNote(prev => ({ ...prev, follow_up_date: e.target.value }))}
                      className="form-input"
                    />
                  </div>
                )}

                <button type="submit" className="btn" disabled={addingNote}>
                  {addingNote ? 'Adding...' : 'Add Note'}
                </button>
              </form>
            </div>

            <div className="notes-list">
              <h3>Notes History</h3>
              {notes.length === 0 ? (
                <p>No notes yet.</p>
              ) : (
                notes.map(note => (
                  <div key={note.id} className={`note-item ${note.is_important ? 'important' : ''}`}>
                    <div className="note-header">
                      <div className="note-meta">
                        <span className="note-type">{note.note_type.toUpperCase()}</span>
                        {note.is_important && <span className="important-flag">⭐</span>}
                        <span className="note-date">{formatDate(note.created_at)}</span>
                        <span className="note-author">by {note.created_by_name || 'Unknown'}</span>
                      </div>
                      {note.title && <h4 className="note-title">{note.title}</h4>}
                    </div>
                    <div className="note-content">{note.content}</div>
                    {note.contact_method && (
                      <div className="note-details">
                        Contact: {note.contact_method}
                        {note.contact_duration && ` (${note.contact_duration} min)`}
                      </div>
                    )}
                    {note.requires_follow_up && (
                      <div className="follow-up-info">
                        Follow-up required
                        {note.follow_up_date && ` by ${formatDate(note.follow_up_date)}`}
                        {note.follow_up_completed && ' ✓ Completed'}
                      </div>
                    )}
                  </div>
                ))
              )}
            </div>
          </div>
        )}

        {activeTab === 'activities' && (
          <div className="activities-tab">
            <h3>Activity Timeline</h3>
            {activities.length === 0 ? (
              <p>No activities yet.</p>
            ) : (
              <div className="activities-list">
                {activities.map(activity => (
                  <div key={activity.id} className={`activity-item ${activity.is_system_generated ? 'system' : 'manual'}`}>
                    <div className="activity-icon">
                      {activity.is_system_generated ? '🤖' : '👤'}
                    </div>
                    <div className="activity-content">
                      <div className="activity-header">
                        <h4>{activity.title}</h4>
                        <span className="activity-date">{formatDate(activity.created_at)}</span>
                      </div>
                      {activity.description && (
                        <div className="activity-description">{activity.description}</div>
                      )}
                      {(activity.old_value || activity.new_value) && (
                        <div className="activity-changes">
                          {activity.old_value && <span className="old-value">From: {activity.old_value}</span>}
                          {activity.new_value && <span className="new-value">To: {activity.new_value}</span>}
                        </div>
                      )}
                      <div className="activity-meta">
                        <span className="activity-type">{activity.activity_type.replace('_', ' ').toUpperCase()}</span>
                        {activity.created_by_name && (
                          <span className="activity-author">by {activity.created_by_name}</span>
                        )}
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
};

export default LeadDetails;

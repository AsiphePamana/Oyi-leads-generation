import api from '../lib/api';

export interface Lead {
  id: number;
  first_name: string;
  last_name: string;
  email?: string;  // Email is optional - some leads only have phone numbers
  phone?: string;
  company?: string;
  job_title?: string;
  status: string;
  email_outreach_status: string;
  priority: string;
  estimated_value?: number;
  source_id?: number;
  source_details?: string;
  organization_id: number;
  team_id?: number;
  assigned_to_user_id?: number;
  is_qualified: boolean;
  qualification_notes?: string;
  preferred_contact_method?: string;
  timezone?: string;
  best_contact_time?: string;
  lead_score: number;
  last_contacted_at?: string;
  next_follow_up_at?: string;
  website?: string;
  linkedin_profile?: string;
  notes?: string;
  tags?: string;
  address?: string;  // Business/lead address
  city?: string;     // City location
  industry?: string; // Business industry/category
  is_active: boolean;
  created_at: string;
  updated_at: string;
  created_by_user_id: number;
  full_name?: string;
  is_hot_lead?: boolean;
  days_since_created?: number;
  days_since_last_contact?: number;
}

export interface LeadCreate {
  first_name: string;
  last_name: string;
  email: string;
  phone?: string;
  company?: string;
  job_title?: string;
  status?: string;
  email_outreach_status?: string;
  priority?: string;
  estimated_value?: number;
  source_id?: number;
  source_details?: string;
  organization_id: number;
  team_id?: number;
  assigned_to_user_id?: number;
  is_qualified?: boolean;
  qualification_notes?: string;
  preferred_contact_method?: string;
  timezone?: string;
  best_contact_time?: string;
  lead_score?: number;
  next_follow_up_at?: string;
  website?: string;
  linkedin_profile?: string;
  notes?: string;
  tags?: string;
}

export interface LeadUpdate {
  first_name?: string;
  last_name?: string;
  email?: string;
  phone?: string;
  company?: string;
  job_title?: string;
  status?: string;
  email_outreach_status?: string;
  priority?: string;
  estimated_value?: number;
  source_id?: number;
  source_details?: string;
  team_id?: number;
  assigned_to_user_id?: number;
  is_qualified?: boolean;
  qualification_notes?: string;
  preferred_contact_method?: string;
  timezone?: string;
  best_contact_time?: string;
  lead_score?: number;
  next_follow_up_at?: string;
  website?: string;
  linkedin_profile?: string;
  notes?: string;
  tags?: string;
}

export interface LeadStats {
  total_leads: number;
  new_leads: number;
  qualified_leads: number;
  hot_leads: number;
  leads_this_month: number;
  conversion_rate: number;
  average_lead_score: number;
  total_estimated_value: number;
}

export interface LeadListResponse {
  leads: Lead[];
  total: number;
  page: number;
  pages: number;
  has_next: boolean;
  has_prev: boolean;
  limit: number;
}

export interface LeadFilters {
  skip?: number;
  limit?: number;
  sort_by?: string;
  sort_order?: 'asc' | 'desc';
  status?: string[];
  email_outreach_status?: string[];
  priority?: string[];
  assigned_to_user_id?: number;
  team_id?: number;
  source_id?: number;
  is_qualified?: boolean;
  min_score?: number;
  max_score?: number;
  search?: string;
}

export const leadApi = {
  // Create a new lead
  createLead: (data: LeadCreate) => 
    api.post<Lead>('/leads/', data),

  // Get leads with filters and pagination
  getLeads: (filters?: LeadFilters) => {
    const params = new URLSearchParams();
    if (filters) {
      Object.entries(filters).forEach(([key, value]) => {
        if (value !== undefined && value !== null) {
          if (Array.isArray(value)) {
            value.forEach(v => params.append(key, v.toString()));
          } else {
            params.append(key, value.toString());
          }
        }
      });
    }
    return api.get<LeadListResponse>(`/leads/?${params.toString()}`);
  },

  // Get single lead by ID
  getLead: (id: number) => 
    api.get<Lead>(`/leads/${id}`),

  // Update lead
  updateLead: (id: number, data: LeadUpdate) => 
    api.put<Lead>(`/leads/${id}`, data),

  // Delete lead (soft delete)
  deleteLead: (id: number) => 
    api.delete(`/leads/${id}`),

  // Get lead statistics
  getLeadStats: (organizationId?: number) => {
    const params = organizationId ? `?organization_id=${organizationId}` : '';
    return api.get<LeadStats>(`/leads/stats${params}`);
  },

  // Bulk update leads
  bulkUpdate: (data: { lead_ids: number[]; status?: string; priority?: string; assigned_to_user_id?: number; team_id?: number; tags?: string }) =>
    api.post('/leads/bulk-update', data),
};

export default leadApi;

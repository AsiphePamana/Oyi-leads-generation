import api from '../lib/api';

export interface Campaign {
  id: number;
  name: string;
  subject: string;
  body?: string;
  template_id?: number;
  status: 'draft' | 'scheduled' | 'sending' | 'running' | 'completed' | 'paused' | 'cancelled';
  total_recipients: number;
  emails_sent: number;
  emails_delivered: number;
  emails_opened: number;
  emails_clicked: number;
  emails_bounced: number;
  emails_unsubscribed: number;
  delivery_rate?: number;
  open_rate?: number;
  click_rate?: number;
  bounce_rate?: number;
  unsubscribe_rate?: number;
  scheduled_at?: string;
  started_at?: string;
  completed_at?: string;
  created_at: string;
  updated_at: string;
  user_id: number;
  send_immediately?: boolean;  // Flag for immediate sending
  // Legacy field names for backward compatibility
  sent_count?: number;
  opened_count?: number;
  clicked_count?: number;
  bounced_count?: number;
}

export interface CampaignCreate {
  name: string;
  subject: string;
  body: string;
  organization_id: number;
  email_template_id?: number;
  target_lead_ids: string; // JSON string of lead IDs
  campaign_type?: string;
  scheduled_at?: string;
  send_immediately?: boolean;
  description?: string;
  lead_filters?: string;
  batch_size?: number;
  batch_delay_minutes?: number;
}

export interface CampaignUpdate {
  name?: string;
  subject?: string;
  body?: string;
  status?: 'draft' | 'scheduled' | 'sending' | 'completed' | 'paused';
  scheduled_at?: string;
}

export interface CampaignStats {
  id: number;
  campaign_id: number;
  total_sent: number;
  total_opened: number;
  total_clicked: number;
  total_bounced: number;
  total_replied: number;
  open_rate: number;
  click_rate: number;
  bounce_rate: number;
  reply_rate: number;
}

export interface EmailSend {
  id: number;
  campaign_id: number;
  lead_id: number;
  status: 'pending' | 'sent' | 'delivered' | 'opened' | 'clicked' | 'bounced' | 'failed';
  sent_at?: string;
  delivered_at?: string;
  opened_at?: string;
  clicked_at?: string;
  bounced_at?: string;
  error_message?: string;
}

export interface CampaignListResponse {
  campaigns: Campaign[];
  total: number;
  page: number;
  pages: number;
}

export interface CampaignFilters {
  organization_id?: number;
  skip?: number;
  limit?: number;
  status?: string;
  search?: string;
  sort_by?: string;
  sort_order?: 'asc' | 'desc';
}

export const campaignApi = {
  // Create a new campaign
  createCampaign: (data: CampaignCreate) => 
    api.post<Campaign>('/campaigns/', data),

  // Get campaigns with filters and pagination
  getCampaigns: (filters?: CampaignFilters) => {
    const params = new URLSearchParams();
    if (filters) {
      Object.entries(filters).forEach(([key, value]) => {
        if (value !== undefined && value !== null) {
          params.append(key, value.toString());
        }
      });
    }
    return api.get<CampaignListResponse>(`/campaigns/?${params.toString()}`);
  },

  // Get single campaign by ID
  getCampaign: (id: number) => 
    api.get<Campaign>(`/campaigns/${id}`),

  // Update campaign
  updateCampaign: (id: number, data: CampaignUpdate) => 
    api.put<Campaign>(`/campaigns/${id}`, data),

  // Delete campaign
  deleteCampaign: (id: number) => 
    api.delete(`/campaigns/${id}`),

  // Send campaign
  sendCampaign: (id: number) =>
    api.post<{ message: string; status: string }>(`/campaigns/${id}/actions`, { action: 'start' }),

  // Pause campaign
  pauseCampaign: (id: number) =>
    api.post<{ message: string; status: string }>(`/campaigns/${id}/actions`, { action: 'pause' }),

  // Resume campaign
  resumeCampaign: (id: number) =>
    api.post<{ message: string; status: string }>(`/campaigns/${id}/actions`, { action: 'resume' }),

  // Get campaign statistics
  getCampaignStats: (id: number) =>
    api.get<CampaignStats>(`/campaigns/${id}/stats`),

  // Get campaign status (for polling)
  getCampaignStatus: (id: number) =>
    api.get<{
      campaign_id: number;
      status: string;
      total_recipients: number;
      emails_sent: number;
      emails_opened: number;
      emails_clicked: number;
      progress_percentage: number;
      last_updated: string;
    }>(`/campaigns/${id}/status`),

  // Get campaign email sends
  getCampaignSends: (id: number, filters?: { skip?: number; limit?: number; status?: string }) => {
    const params = new URLSearchParams();
    if (filters) {
      Object.entries(filters).forEach(([key, value]) => {
        if (value !== undefined && value !== null) {
          params.append(key, value.toString());
        }
      });
    }
    return api.get<EmailSend[]>(`/campaigns/${id}/sends?${params.toString()}`);
  },

  // Send test email
  sendTestEmail: (campaignId: number, testEmail: string) =>
    api.post(`/campaigns/${campaignId}/test`, { test_email: testEmail }),

  // Start campaign (alias for sendCampaign)
  startCampaign: (id: number) =>
    api.post<{ message: string; status: string }>(`/campaigns/${id}/actions`, { action: 'start' }),

  // Get quota info
  getQuotaInfo: (organizationId: number) => 
    api.get<{
      has_package: boolean;
      package: any;
      quotas: {
        campaigns: { current: number; limit: number; remaining: number; exceeded: boolean };
        leads: { current: number; limit: number; remaining: number; exceeded: boolean };
        emails: { current: number; limit: number; remaining: number; exceeded: boolean };
        team_members: { current: number; limit: number; remaining: number; exceeded: boolean };
      };
      features: any;
    }>(`/campaigns/quotas?organization_id=${organizationId}`)
      .then(response => response.data),
};

export default campaignApi;

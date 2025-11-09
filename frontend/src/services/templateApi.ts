import api from '../lib/api';

export type TemplateType = 
  | 'cold_outreach'
  | 'follow_up'
  | 'meeting_request'
  | 'thank_you'
  | 'nurture'
  | 'promotional'
  | 'custom';

export interface AttachmentMetadata {
  filename: string;
  path: string;
  size: number;
  content_type: string;
  uploaded_at?: string;
}

export interface EmailTemplate {
  id: number;
  name: string;
  description?: string;
  template_type: TemplateType;
  subject: string;
  html_content?: string;
  text_content?: string;
  variables?: string;  // JSON string
  attachments?: AttachmentMetadata[];  // File attachments
  is_active: boolean;
  is_default: boolean;
  created_by_id: number;
  organization_id: number;
  created_at: string;
  updated_at?: string;
}

export interface TemplateCreate {
  name: string;
  description?: string;
  template_type: TemplateType;
  subject: string;
  html_content?: string;
  text_content?: string;
  variables?: string;
  attachments?: AttachmentMetadata[];
  is_active?: boolean;
  is_default?: boolean;
  organization_id: number;
}

export interface TemplateUpdate {
  name?: string;
  description?: string;
  template_type?: TemplateType;
  subject?: string;
  html_content?: string;
  text_content?: string;
  variables?: string;
  attachments?: AttachmentMetadata[];
  is_active?: boolean;
  is_default?: boolean;
}

export interface TemplateListResponse {
  templates: EmailTemplate[];
  total: number;
  page: number;
  per_page: number;
  pages: number;
}

export interface TemplateFilters {
  organization_id: number;
  template_type?: TemplateType;
  is_active?: boolean;
  search?: string;
  page?: number;
  per_page?: number;
}

export interface TemplateVariables {
  lead_variables: string[];
  organization_variables: string[];
  user_variables: string[];
  custom_variables: string[];
}

export interface TemplatePreview {
  subject: string;
  html_content?: string;
  text_content?: string;
  variables_used: Record<string, string>;
}

export const templateApi = {
  // Create a new template
  createTemplate: (data: TemplateCreate) => 
    api.post<EmailTemplate>('/email-templates/', data),

  // Get templates with filters and pagination
  getTemplates: (filters: TemplateFilters) => {
    const params = new URLSearchParams();
    Object.entries(filters).forEach(([key, value]) => {
      if (value !== undefined && value !== null) {
        params.append(key, value.toString());
      }
    });
    return api.get<TemplateListResponse>(`/email-templates/?${params.toString()}`);
  },

  // Get single template by ID
  getTemplate: (id: number) => 
    api.get<EmailTemplate>(`/email-templates/${id}`),

  // Update template
  updateTemplate: (id: number, data: TemplateUpdate) => 
    api.put<EmailTemplate>(`/email-templates/${id}`, data),

  // Delete template
  deleteTemplate: (id: number) => 
    api.delete(`/email-templates/${id}`),

  // Duplicate template
  duplicateTemplate: (id: number, newName: string) =>
    api.post<EmailTemplate>(`/email-templates/${id}/duplicate?new_name=${encodeURIComponent(newName)}`),

  // Get available template variables
  getAvailableVariables: () =>
    api.get<TemplateVariables>('/email-templates/variables/available'),

  // Preview template with sample data
  previewTemplate: (id: number, leadId?: number) => {
    const params = leadId ? `?lead_id=${leadId}` : '';
    return api.post<TemplatePreview>(`/email-templates/${id}/preview${params}`);
  },
};

export default templateApi;

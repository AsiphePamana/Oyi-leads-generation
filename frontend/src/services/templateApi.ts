import api from '../lib/api';

export interface EmailTemplate {
  id: number;
  name: string;
  category: string;
  subject: string;
  body: string;
  variables: string[];
  created_at: string;
  updated_at: string;
  user_id: number;
}

export interface TemplateCreate {
  name: string;
  category: string;
  subject: string;
  body: string;
  variables?: string[];
}

export interface TemplateUpdate {
  name?: string;
  category?: string;
  subject?: string;
  body?: string;
  variables?: string[];
}

export interface TemplateListResponse {
  templates: EmailTemplate[];
  total: number;
  page: number;
  pages: number;
}

export interface TemplateFilters {
  organization_id?: number;
  skip?: number;
  limit?: number;
  category?: string;
  search?: string;
}

export const templateApi = {
  // Create a new template
  createTemplate: (data: TemplateCreate) => 
    api.post<EmailTemplate>('/email-templates/', data),

  // Get templates with filters and pagination
  getTemplates: (filters?: TemplateFilters) => {
    const params = new URLSearchParams();
    if (filters) {
      Object.entries(filters).forEach(([key, value]) => {
        if (value !== undefined && value !== null) {
          params.append(key, value.toString());
        }
      });
    }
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
  duplicateTemplate: (id: number) =>
    api.post<EmailTemplate>(`/email-templates/${id}/duplicate`, {}),
};

export default templateApi;

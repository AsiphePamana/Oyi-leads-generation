import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: `${API_BASE_URL}/api/v1`,
  headers: {
    'Content-Type': 'application/json',
  },
  withCredentials: true,
});

// Add auth token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token') || localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export interface User {
  id: number;
  email: string;
  full_name?: string;
  first_name?: string;
  last_name?: string;
  company_name?: string;
  role?: string;
  is_active: boolean;
  is_superuser?: boolean;
  is_email_verified?: boolean;
  organization_count?: number;
  team_count?: number;
  created_at: string;
  updated_at?: string;
}

export interface Organization {
  id: number;
  name: string;
  description?: string;
  website?: string;
  member_count?: number;
  team_count?: number;
  created_at: string;
  updated_at?: string;
  is_trial?: boolean;
  trial_days_remaining?: number;
  trial_end_date?: string;
}

export const authAPI = {
  login: (email: string, password: string) =>
    api.post('/auth/login', { email, password }),
  register: (data: {
    email: string;
    password: string;
    first_name?: string;
    last_name?: string;
    company_name?: string;
  }) => api.post('/auth/register', data),
  me: () => api.get<User>('/auth/me'),
  getCurrentUser: () => api.get<User>('/auth/me'),
  logout: () => api.post('/auth/logout'),
};

export const usersAPI = {
  getAll: () => api.get<User[]>('/users/'),
  list: () => api.get<User[]>('/users/'),
  getById: (id: number) => api.get<User>(`/users/${id}`),
  getProfile: () => api.get<User>('/users/profile'),
  create: (data: Partial<User>) => api.post<User>('/users/', data),
  update: (id: number, data: Partial<User>) => api.put<User>(`/users/${id}`, data),
  delete: (id: number) => api.delete(`/users/${id}`),
};

export const organizationsAPI = {
  getAll: () => api.get<Organization[]>('/organizations/'),
  list: () => api.get<Organization[]>('/organizations/'),
  getById: (id: number) => api.get<Organization>(`/organizations/${id}`),
  create: (data: Partial<Organization>) => api.post<Organization>('/organizations/', data),
  update: (id: number, data: Partial<Organization>) =>
    api.put<Organization>(`/organizations/${id}`, data),
  delete: (id: number) => api.delete(`/organizations/${id}`),
};

export default api;

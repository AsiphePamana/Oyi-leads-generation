import axios from 'axios';

// Get API URL from environment variable
// In development: defaults to localhost
// In production (Render): uses VITE_API_URL env var
const ENV_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';

// Normalize URL - remove trailing slash and ensure /api/v1 suffix
const normalizeUrl = (url: string) => {
  const clean = url.replace(/\/$/, ''); // Remove trailing slash
  return clean.endsWith('/api/v1') ? clean : `${clean}/api/v1`;
};

export const API_URL = normalizeUrl(ENV_URL);
export const API_BASE_URL = API_URL.replace(/\/api\/v1$/, '');

// Log configuration (helpful for debugging)
console.log('[API] Configuration:', {
  VITE_API_URL: import.meta.env.VITE_API_URL,
  API_URL,
  API_BASE_URL,
  DEV: import.meta.env.DEV,
  MODE: import.meta.env.MODE
});

const api = axios.create({
  baseURL: API_URL,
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
  console.log('[API] Request:', {
    method: config.method?.toUpperCase(),
    url: config.url,
    baseURL: config.baseURL,
    fullURL: `${config.baseURL}${config.url}`,
    headers: config.headers
  });
  return config;
});

// Add response interceptor for sliding session management
api.interceptors.response.use(
  (response) => {
    console.log('[API] Response:', {
      status: response.status,
      url: response.config.url,
      headers: response.headers
    });
    
    // Sliding Session: Check for new token in response headers
    const newToken = response.headers['x-new-token'];
    
    if (newToken) {
      const oldToken = localStorage.getItem('token') || localStorage.getItem('access_token');
      
      // Replace old token with new token
      localStorage.setItem('token', newToken);
      localStorage.setItem('access_token', newToken);
      
      console.log('[API] ✅ Session extended - token refreshed');
      
      // Dispatch custom event for token refresh
      window.dispatchEvent(new CustomEvent('tokenRefreshed', {
        detail: { newToken, oldToken }
      }));
    }
    
    return response;
  },
  (error) => {
    console.error('[API] Error:', {
      message: error.message,
      status: error.response?.status,
      url: error.config?.url,
      headers: error.response?.headers
    });
    
    // Handle 401 Unauthorized - token expired
    if (error.response?.status === 401) {
      console.log('[API] ❌ Session expired - triggering recovery flow');
      
      // Dispatch session expiration event for recovery handling
      window.dispatchEvent(new CustomEvent('sessionExpired', {
        detail: { 
          error: error.response?.data,
          url: error.config?.url,
          timestamp: Date.now()
        }
      }));
      
      // Clear tokens
      localStorage.removeItem('token');
      localStorage.removeItem('access_token');
      
      // Redirect to login (only if not already on login page)
      if (!window.location.pathname.includes('/login')) {
        window.location.href = '/login';
      }
    }
    
    return Promise.reject(error);
  }
);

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

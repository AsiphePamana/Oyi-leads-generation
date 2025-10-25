/**
 * Global Application Configuration
 * Sets up API URL that can be used throughout the application
 */

// Get API URL from environment variable
const ENV_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';

// Normalize URL
const normalizeUrl = (url: string) => {
  const clean = url.replace(/\/$/, '');
  return clean.endsWith('/api/v1') ? clean : `${clean}/api/v1`;
};

export const API_CONFIG = {
  API_URL: normalizeUrl(ENV_URL),
  BASE_URL: normalizeUrl(ENV_URL).replace(/\/api\/v1$/, ''),
  WS_URL: normalizeUrl(ENV_URL).replace('http', 'ws').replace('/api/v1', '/ws'),
};

// Make it globally available for legacy code using fetch()
declare global {
  interface Window {
    API_URL: string;
    API_BASE_URL: string;
  }
}

if (typeof window !== 'undefined') {
  window.API_URL = API_CONFIG.API_URL;
  window.API_BASE_URL = API_CONFIG.BASE_URL;
  
  console.log('[Config] API URL:', window.API_URL);
}

export default API_CONFIG;

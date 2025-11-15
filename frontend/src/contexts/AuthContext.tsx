import React, { createContext, useContext, useEffect, useState, ReactNode } from 'react';
import { authAPI } from '../lib/api';
import { User, AuthContextType } from '../types/user';

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

interface AuthProviderProps {
  children: ReactNode;
}

export const AuthProvider: React.FC<AuthProviderProps> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const [sessionExpiresAt, setSessionExpiresAt] = useState<Date | null>(null);

  const login = async (email: string, password: string) => {
    try {
      console.log('[AuthContext] Starting login...');
      const response = await authAPI.login(email, password);
      const { access_token } = response.data;
      console.log('[AuthContext] Login successful, token received');
      
      // Store token
      localStorage.setItem('token', access_token);
      localStorage.setItem('access_token', access_token);
      console.log('[AuthContext] Token stored in localStorage');
      
      // Set initial session expiration (24 hours from now)
      const expiresAt = new Date();
      expiresAt.setHours(expiresAt.getHours() + 24);
      setSessionExpiresAt(expiresAt);
      console.log(`[AuthContext] Session expires at: ${expiresAt.toLocaleString()}`);
      
      // Get user data
      console.log('[AuthContext] Calling refreshUser...');
      const userData = await refreshUser();
      console.log('[AuthContext] refreshUser completed');
      
      // Return user data for immediate use in LoginForm
      return userData as any;
    } catch (error) {
      console.error('[AuthContext] Login failed:', error);
      throw error;
    }
  };

  const register = async (
    email: string, 
    password: string, 
    firstName?: string, 
    lastName?: string,
    companyName?: string
  ) => {
    try {
      const response = await authAPI.register({
        email,
        password,
        first_name: firstName,
        last_name: lastName,
        company_name: companyName,
      });
      
      // DO NOT auto-login - user must verify email first
      console.log('Registration successful - user must verify email before login');
    } catch (error) {
      console.error('Registration failed:', error);
      throw error;
    }
  };

  const logout = () => {
    localStorage.removeItem('access_token');
    localStorage.removeItem('token');
    setUser(null);
    setSessionExpiresAt(null);
    console.log('[AuthContext] Logged out - session cleared');
    window.location.href = '/login';
  };

  const refreshUser = async () => {
    try {
      console.log('[AuthContext] refreshUser: Fetching user data from /me...');
      const response = await authAPI.getCurrentUser();
      console.log('[AuthContext] refreshUser: Response received:', response.data);
      // Cast to our User type which includes package fields
      setUser(response.data as any);
      console.log('[AuthContext] refreshUser: User state updated');
      return response.data; // Return user data for immediate use
    } catch (error) {
      console.error('[AuthContext] Failed to get user:', error);
      console.error('[AuthContext] Error details:', error);
      localStorage.removeItem('access_token');
      localStorage.removeItem('token');
      setUser(null);
      console.log('[AuthContext] Tokens removed, user set to null');
      throw error; // Re-throw to handle in login
    }
  };

  // Listen for token refresh events from API interceptor
  useEffect(() => {
    const handleTokenRefresh = (event: Event) => {
      const customEvent = event as CustomEvent;
      const { newToken } = customEvent.detail;
      
      // Update session expiration (24 hours from now)
      const expiresAt = new Date();
      expiresAt.setHours(expiresAt.getHours() + 24);
      setSessionExpiresAt(expiresAt);
      
      console.log(`[AuthContext] ✅ Session extended until ${expiresAt.toLocaleString()}`);
    };

    window.addEventListener('tokenRefreshed', handleTokenRefresh);
    
    return () => {
      window.removeEventListener('tokenRefreshed', handleTokenRefresh);
    };
  }, []);

  useEffect(() => {
    const initAuth = async () => {
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      if (token) {
        // Set initial session expiration
        const expiresAt = new Date();
        expiresAt.setHours(expiresAt.getHours() + 24);
        setSessionExpiresAt(expiresAt);
        
        await refreshUser();
      }
      setLoading(false);
    };

    initAuth();
  }, []);

  const value: AuthContextType = {
    user,
    loading,
    login,
    register,
    logout,
    refreshUser,
    sessionExpiresAt,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
};

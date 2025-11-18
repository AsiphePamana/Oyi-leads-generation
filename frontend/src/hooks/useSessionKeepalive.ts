import { useEffect, useRef, useCallback } from 'react';
import { authAPI } from '../lib/api';
import { useAuth } from '../contexts/AuthContext';

interface UseSessionKeepaliveOptions {
  /**
   * Interval in milliseconds between keepalive calls
   * Default: 10 minutes (600,000 ms)
   */
  interval?: number;
  
  /**
   * Whether keepalive is currently active
   * Set to true during long operations like lead generation
   */
  isActive?: boolean;
  
  /**
   * Optional callback when keepalive succeeds
   */
  onKeepaliveSuccess?: () => void;
  
  /**
   * Optional callback when keepalive fails
   */
  onKeepaliveError?: (error: any) => void;
}

/**
 * Hook to maintain session during long-running operations
 * 
 * Automatically sends periodic API calls to extend the user's session
 * during active operations like lead generation to prevent session expiration.
 * 
 * Usage:
 * ```tsx
 * const { startKeepalive, stopKeepalive, isKeepaliveActive } = useSessionKeepalive({
 *   interval: 10 * 60 * 1000, // 10 minutes
 *   onKeepaliveSuccess: () => console.log('Session extended'),
 *   onKeepaliveError: (error) => console.error('Keepalive failed:', error)
 * });
 * 
 * // Start keepalive when beginning lead generation
 * const startScraping = () => {
 *   startKeepalive();
 *   // ... start scraping logic
 * };
 * 
 * // Stop keepalive when operation completes
 * const onScrapingComplete = () => {
 *   stopKeepalive();
 *   // ... handle completion
 * };
 * ```
 */
export const useSessionKeepalive = (options: UseSessionKeepaliveOptions = {}) => {
  const {
    interval = 10 * 60 * 1000, // 10 minutes default
    isActive = false,
    onKeepaliveSuccess,
    onKeepaliveError
  } = options;

  const { user, sessionExpiresAt } = useAuth();
  const intervalRef = useRef<number | null>(null);
  const isActiveRef = useRef<boolean>(false);

  /**
   * Send a keepalive request to extend the session
   */
  const sendKeepalive = useCallback(async () => {
    if (!user || !isActiveRef.current) {
      return;
    }

    try {
      console.log('[SessionKeepalive] 🔄 Sending keepalive request...');
      
      // Call /auth/me endpoint which triggers token refresh
      await authAPI.getCurrentUser();
      
      console.log('[SessionKeepalive] ✅ Session extended successfully');
      
      if (onKeepaliveSuccess) {
        onKeepaliveSuccess();
      }
    } catch (error) {
      console.error('[SessionKeepalive] ❌ Keepalive failed:', error);
      
      if (onKeepaliveError) {
        onKeepaliveError(error);
      }
      
      // If keepalive fails, stop the interval to prevent spam
      if (intervalRef.current) {
        window.clearInterval(intervalRef.current);
        intervalRef.current = null;
        isActiveRef.current = false;
      }
    }
  }, [user, onKeepaliveSuccess, onKeepaliveError]);

  /**
   * Start the keepalive mechanism
   */
  const startKeepalive = useCallback(() => {
    if (!user) {
      console.warn('[SessionKeepalive] Cannot start keepalive - no user logged in');
      return;
    }

    if (isActiveRef.current) {
      console.log('[SessionKeepalive] Keepalive already active');
      return;
    }

    console.log(`[SessionKeepalive] 🚀 Starting keepalive (interval: ${interval / 1000}s)`);
    
    isActiveRef.current = true;
    
    // Send initial keepalive immediately
    sendKeepalive();
    
    // Set up periodic keepalive
    intervalRef.current = window.setInterval(sendKeepalive, interval);
  }, [user, interval, sendKeepalive]);

  /**
   * Stop the keepalive mechanism
   */
  const stopKeepalive = useCallback(() => {
    console.log('[SessionKeepalive] 🛑 Stopping keepalive');
    
    isActiveRef.current = false;
    
    if (intervalRef.current) {
      window.clearInterval(intervalRef.current);
      intervalRef.current = null;
    }
  }, []);

  /**
   * Get current keepalive status
   */
  const isKeepaliveActive = isActiveRef.current;

  // Auto-start/stop based on isActive prop
  useEffect(() => {
    if (isActive && !isActiveRef.current) {
      startKeepalive();
    } else if (!isActive && isActiveRef.current) {
      stopKeepalive();
    }
  }, [isActive, startKeepalive, stopKeepalive]);

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      if (intervalRef.current) {
        window.clearInterval(intervalRef.current);
      }
    };
  }, []);

  // Log session expiration info for debugging
  useEffect(() => {
    if (sessionExpiresAt && isActiveRef.current) {
      const timeUntilExpiry = sessionExpiresAt.getTime() - Date.now();
      const minutesUntilExpiry = Math.round(timeUntilExpiry / (1000 * 60));
      
      console.log(`[SessionKeepalive] 📊 Session expires in ${minutesUntilExpiry} minutes`);
    }
  }, [sessionExpiresAt]);

  return {
    startKeepalive,
    stopKeepalive,
    isKeepaliveActive,
    sendKeepalive
  };
};

export default useSessionKeepalive;

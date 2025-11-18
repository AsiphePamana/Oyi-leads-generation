import { useEffect, useCallback, useState } from 'react';
import { useAuth } from '../contexts/AuthContext';

interface SessionRecoveryState {
  activeTaskId?: string;
  taskType?: string;
  startTime?: number;
  progress?: any;
  lastKnownStatus?: string;
}

interface UseSessionRecoveryOptions {
  /**
   * Called when session expires during an operation
   */
  onSessionExpired?: (recoveryState: SessionRecoveryState) => void;
  
  /**
   * Called when session is recovered and operations should resume
   */
  onSessionRecovered?: (recoveryState: SessionRecoveryState) => void;
  
  /**
   * Storage key for recovery state
   */
  storageKey?: string;
}

/**
 * Hook to handle session recovery after re-authentication
 * 
 * Saves operation state before session expiration and restores it after
 * successful re-authentication, allowing users to resume their work.
 * 
 * Usage:
 * ```tsx
 * const { 
 *   saveRecoveryState, 
 *   clearRecoveryState, 
 *   hasRecoveryState,
 *   recoveryState 
 * } = useSessionRecovery({
 *   onSessionExpired: (state) => {
 *     console.log('Session expired during:', state.taskType);
 *     // Show re-authentication modal
 *   },
 *   onSessionRecovered: (state) => {
 *     console.log('Session recovered, resuming:', state.taskType);
 *     // Resume the operation
 *   }
 * });
 * 
 * // Save state when starting an operation
 * const startScraping = (taskId: string) => {
 *   saveRecoveryState({
 *     activeTaskId: taskId,
 *     taskType: 'lead_generation',
 *     startTime: Date.now()
 *   });
 *   // ... start operation
 * };
 * 
 * // Clear state when operation completes
 * const onComplete = () => {
 *   clearRecoveryState();
 * };
 * ```
 */
export const useSessionRecovery = (options: UseSessionRecoveryOptions = {}) => {
  const {
    onSessionExpired,
    onSessionRecovered,
    storageKey = 'oyi_session_recovery'
  } = options;

  const { user } = useAuth();
  const [recoveryState, setRecoveryState] = useState<SessionRecoveryState | null>(null);

  /**
   * Save current operation state for recovery
   */
  const saveRecoveryState = useCallback((state: SessionRecoveryState) => {
    console.log('[SessionRecovery] 💾 Saving recovery state:', state);
    
    const recoveryData = {
      ...state,
      timestamp: Date.now(),
      userId: user?.id
    };
    
    localStorage.setItem(storageKey, JSON.stringify(recoveryData));
    setRecoveryState(state);
  }, [user?.id, storageKey]);

  /**
   * Update existing recovery state
   */
  const updateRecoveryState = useCallback((updates: Partial<SessionRecoveryState>) => {
    const existingState = getStoredRecoveryState();
    if (existingState) {
      const updatedState = { ...existingState, ...updates };
      saveRecoveryState(updatedState);
    }
  }, [saveRecoveryState]);

  /**
   * Clear recovery state
   */
  const clearRecoveryState = useCallback(() => {
    console.log('[SessionRecovery] 🗑️ Clearing recovery state');
    localStorage.removeItem(storageKey);
    setRecoveryState(null);
  }, [storageKey]);

  /**
   * Get stored recovery state
   */
  const getStoredRecoveryState = useCallback((): SessionRecoveryState | null => {
    try {
      const stored = localStorage.getItem(storageKey);
      if (!stored) return null;

      const data = JSON.parse(stored);
      
      // Check if recovery data is for current user
      if (data.userId && user?.id && data.userId !== user.id) {
        console.log('[SessionRecovery] Recovery state is for different user, clearing');
        localStorage.removeItem(storageKey);
        return null;
      }

      // Check if recovery data is not too old (24 hours)
      const age = Date.now() - (data.timestamp || 0);
      if (age > 24 * 60 * 60 * 1000) {
        console.log('[SessionRecovery] Recovery state is too old, clearing');
        localStorage.removeItem(storageKey);
        return null;
      }

      return data;
    } catch (error) {
      console.error('[SessionRecovery] Error parsing recovery state:', error);
      localStorage.removeItem(storageKey);
      return null;
    }
  }, [storageKey, user?.id]);

  /**
   * Check if there's valid recovery state
   */
  const hasRecoveryState = useCallback((): boolean => {
    return getStoredRecoveryState() !== null;
  }, [getStoredRecoveryState]);

  /**
   * Trigger session recovery
   */
  const triggerRecovery = useCallback(() => {
    const state = getStoredRecoveryState();
    if (state && onSessionRecovered) {
      console.log('[SessionRecovery] 🔄 Triggering session recovery:', state);
      onSessionRecovered(state);
    }
  }, [getStoredRecoveryState, onSessionRecovered]);

  /**
   * Handle session expiration
   */
  const handleSessionExpired = useCallback(() => {
    const state = getStoredRecoveryState();
    if (state && onSessionExpired) {
      console.log('[SessionRecovery] ⚠️ Session expired during operation:', state);
      onSessionExpired(state);
    }
  }, [getStoredRecoveryState, onSessionExpired]);

  // Load recovery state on mount
  useEffect(() => {
    const state = getStoredRecoveryState();
    if (state) {
      console.log('[SessionRecovery] 📂 Found existing recovery state:', state);
      setRecoveryState(state);
    }
  }, [getStoredRecoveryState]);

  // Check for recovery when user logs in
  useEffect(() => {
    if (user && hasRecoveryState()) {
      console.log('[SessionRecovery] 🔑 User logged in with recovery state available');
      // Small delay to ensure auth state is fully settled
      setTimeout(() => {
        triggerRecovery();
      }, 1000);
    }
  }, [user, hasRecoveryState, triggerRecovery]);

  // Listen for storage changes (multi-tab support)
  useEffect(() => {
    const handleStorageChange = (event: StorageEvent) => {
      if (event.key === storageKey) {
        const state = getStoredRecoveryState();
        setRecoveryState(state);
      }
    };

    window.addEventListener('storage', handleStorageChange);
    return () => window.removeEventListener('storage', handleStorageChange);
  }, [storageKey, getStoredRecoveryState]);

  // Listen for session expiration events
  useEffect(() => {
    const handleSessionExpired = () => {
      handleSessionExpired();
    };

    // Listen for 401 errors that indicate session expiration
    window.addEventListener('sessionExpired', handleSessionExpired);
    
    return () => {
      window.removeEventListener('sessionExpired', handleSessionExpired);
    };
  }, [handleSessionExpired]);

  return {
    // State
    recoveryState,
    hasRecoveryState: hasRecoveryState(),
    
    // Actions
    saveRecoveryState,
    updateRecoveryState,
    clearRecoveryState,
    triggerRecovery,
    
    // Utilities
    getStoredRecoveryState
  };
};

export default useSessionRecovery;

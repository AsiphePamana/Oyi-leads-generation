import React, { useState, useEffect } from 'react';
import { useAuth } from '../contexts/AuthContext';

/**
 * SessionIndicator Component
 * 
 * Displays the remaining session time and updates in real-time.
 * Shows a green indicator when session is active.
 * 
 * Usage:
 * ```tsx
 * import { SessionIndicator } from './components/SessionIndicator';
 * 
 * // In your header/navbar
 * <SessionIndicator />
 * ```
 */
export const SessionIndicator: React.FC = () => {
  const { sessionExpiresAt, user } = useAuth();
  const [timeRemaining, setTimeRemaining] = useState<string>('');

  useEffect(() => {
    if (!user || !sessionExpiresAt) return;

    // Update time remaining every minute
    const interval = setInterval(() => {
      const now = new Date();
      const diff = sessionExpiresAt.getTime() - now.getTime();

      if (diff <= 0) {
        setTimeRemaining('Session expired');
        return;
      }

      const hours = Math.floor(diff / (1000 * 60 * 60));
      const minutes = Math.floor((diff % (1000 * 60 * 60)) / (1000 * 60));
      
      if (hours > 0) {
        setTimeRemaining(`${hours}h ${minutes}m`);
      } else {
        setTimeRemaining(`${minutes}m`);
      }
    }, 60000); // Update every minute

    // Initial update
    const now = new Date();
    const diff = sessionExpiresAt.getTime() - now.getTime();
    const hours = Math.floor(diff / (1000 * 60 * 60));
    const minutes = Math.floor((diff % (1000 * 60 * 60)) / (1000 * 60));
    
    if (hours > 0) {
      setTimeRemaining(`${hours}h ${minutes}m`);
    } else {
      setTimeRemaining(`${minutes}m`);
    }

    return () => clearInterval(interval);
  }, [sessionExpiresAt, user]);

  if (!user) return null;

  return (
    <div className="flex items-center gap-2 text-sm text-gray-600 dark:text-gray-400">
      <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
      <span title={`Session expires at ${sessionExpiresAt?.toLocaleString()}`}>
        Session: {timeRemaining || 'Active'}
      </span>
    </div>
  );
};

/**
 * SessionTimeoutWarning Component
 * 
 * Shows a warning when session is about to expire (< 5 minutes remaining).
 * Encourages user to make an action to extend the session.
 * 
 * Usage:
 * ```tsx
 * import { SessionTimeoutWarning } from './components/SessionIndicator';
 * 
 * // In your main layout
 * <SessionTimeoutWarning />
 * ```
 */
export const SessionTimeoutWarning: React.FC = () => {
  const { sessionExpiresAt, user } = useAuth();
  const [showWarning, setShowWarning] = useState(false);
  const [minutesRemaining, setMinutesRemaining] = useState(0);

  useEffect(() => {
    if (!user || !sessionExpiresAt) return;

    const checkTimeout = setInterval(() => {
      const now = new Date();
      const diff = sessionExpiresAt.getTime() - now.getTime();
      const minutes = Math.floor(diff / (1000 * 60));

      setMinutesRemaining(minutes);
      
      // Show warning if less than 5 minutes remaining
      setShowWarning(minutes < 5 && minutes > 0);
    }, 30000); // Check every 30 seconds

    // Initial check
    const now = new Date();
    const diff = sessionExpiresAt.getTime() - now.getTime();
    const minutes = Math.floor(diff / (1000 * 60));
    setMinutesRemaining(minutes);
    setShowWarning(minutes < 5 && minutes > 0);

    return () => clearInterval(checkTimeout);
  }, [sessionExpiresAt, user]);

  if (!showWarning) return null;

  return (
    <div className="fixed bottom-4 right-4 bg-yellow-100 dark:bg-yellow-900 border-l-4 border-yellow-500 p-4 rounded shadow-lg z-50 max-w-sm">
      <div className="flex items-start gap-3">
        <svg 
          className="w-5 h-5 text-yellow-500 flex-shrink-0 mt-0.5" 
          fill="currentColor" 
          viewBox="0 0 20 20"
        >
          <path 
            fillRule="evenodd" 
            d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" 
            clipRule="evenodd" 
          />
        </svg>
        <div>
          <p className="font-medium text-yellow-800 dark:text-yellow-200">
            Session expiring soon
          </p>
          <p className="text-sm text-yellow-700 dark:text-yellow-300 mt-1">
            {minutesRemaining} minute{minutesRemaining !== 1 ? 's' : ''} remaining. 
            Make any action to extend your session.
          </p>
        </div>
      </div>
    </div>
  );
};

export default SessionIndicator;

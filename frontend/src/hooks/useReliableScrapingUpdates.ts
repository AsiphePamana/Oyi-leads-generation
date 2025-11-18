import { useEffect, useState, useCallback, useRef } from 'react';
import { useWebSocket, WebSocketNotification } from './useWebSocket';
import { useScrapingJobState, ScrapingJob } from './useScrapingJobState';
import { useAuth } from '../contexts/AuthContext';
import { useSessionKeepalive } from './useSessionKeepalive';

interface UseReliableScrapingUpdatesOptions {
  onJobComplete?: (job: ScrapingJob) => void;
  onJobFailed?: (job: ScrapingJob) => void;
  onProgress?: (notification: WebSocketNotification) => void;
  pollingInterval?: number;
  fallbackToPollingAfter?: number; // ms to wait before falling back to polling
}

export const useReliableScrapingUpdates = (options: UseReliableScrapingUpdatesOptions = {}) => {
  const {
    onJobComplete,
    onJobFailed,
    onProgress,
    pollingInterval = 5000,
    fallbackToPollingAfter = 10000 // 10 seconds
  } = options;

  const { user } = useAuth();
  const [connectionStrategy, setConnectionStrategy] = useState<'websocket' | 'polling' | 'hybrid'>('websocket');
  const [lastWebSocketActivity, setLastWebSocketActivity] = useState<Date | null>(null);
  
  const fallbackTimeoutRef = useRef<number | null>(null);
  const strategyRef = useRef<'websocket' | 'polling' | 'hybrid'>('websocket');

  // Session keepalive during active scraping
  const { startKeepalive, stopKeepalive, isKeepaliveActive } = useSessionKeepalive({
    interval: 10 * 60 * 1000, // 10 minutes
    onKeepaliveSuccess: () => {
      console.log('[ReliableUpdates] ✅ Session extended during scraping');
    },
    onKeepaliveError: (error) => {
      console.error('[ReliableUpdates] ❌ Session keepalive failed:', error);
    }
  });

  // WebSocket connection
  const {
    isConnected: wsConnected,
    lastNotification,
    connectionHealth,
    reconnect: reconnectWebSocket,
    disconnect: disconnectWebSocket
  } = useWebSocket(
    user?.id || '',
    localStorage.getItem('access_token') || '',
    {
      onNotification: (notification) => {
        setLastWebSocketActivity(new Date());
        
        // Reset fallback timer since we received a message
        if (fallbackTimeoutRef.current) {
          window.clearTimeout(fallbackTimeoutRef.current);
          fallbackTimeoutRef.current = null;
        }
        
        // Handle scraping progress notifications
        if (notification.type === 'scraping_progress' || notification.type === 'scraping_complete') {
          if (onProgress) {
            onProgress(notification);
          }
          
          // Update job state if we have job info
          if (notification.job_id) {
            const jobUpdate: Partial<ScrapingJob> = {
              progress_percentage: notification.percentage || 0,
              total_found: notification.total || 0,
              total_leads_created: notification.sent || 0
            };
            
            if (notification.type === 'scraping_complete') {
              jobUpdate.status = 'completed';
            }
            
            updateJob(notification.job_id, jobUpdate);
          }
        }
        
        console.log('[ReliableUpdates] WebSocket notification:', notification);
      },
      reconnectInterval: 3000,
      maxReconnectAttempts: 5,
      heartbeatInterval: 30000
    }
  );

  // Job state management with polling fallback
  const {
    activeJobs,
    isLoading: jobsLoading,
    addJob,
    updateJob,
    removeJob,
    fetchActiveJobs,
    getJobStatus,
    hasActiveJobs
  } = useScrapingJobState({
    pollingInterval,
    onJobComplete: (job) => {
      console.log('[ReliableUpdates] Job completed via polling:', job);
      if (onJobComplete) {
        onJobComplete(job);
      }
      removeJob(job.job_id);
      
      // Stop keepalive if no more active jobs
      if (activeJobs.length <= 1 && isKeepaliveActive) {
        console.log('[ReliableUpdates] 🛑 Stopping session keepalive - no more active jobs');
        stopKeepalive();
      }
    },
    onJobFailed: (job) => {
      console.log('[ReliableUpdates] Job failed via polling:', job);
      if (onJobFailed) {
        onJobFailed(job);
      }
      removeJob(job.job_id);
      
      // Stop keepalive if no more active jobs
      if (activeJobs.length <= 1 && isKeepaliveActive) {
        console.log('[ReliableUpdates] 🛑 Stopping session keepalive - no more active jobs');
        stopKeepalive();
      }
    },
    enablePolling: connectionStrategy === 'polling' || connectionStrategy === 'hybrid'
  });

  // Monitor WebSocket health and switch strategies
  const checkConnectionHealth = useCallback(() => {
    if (!wsConnected) {
      console.log('[ReliableUpdates] WebSocket disconnected, switching to polling');
      setConnectionStrategy('polling');
      return;
    }

    // Check if we've received recent activity
    if (lastWebSocketActivity) {
      const timeSinceActivity = Date.now() - lastWebSocketActivity.getTime();
      
      if (timeSinceActivity > fallbackToPollingAfter && hasActiveJobs) {
        console.log(`[ReliableUpdates] No WebSocket activity for ${timeSinceActivity}ms, switching to hybrid mode`);
        setConnectionStrategy('hybrid');
      }
    }

    // Check connection health metrics
    if (connectionHealth.missedPongs >= 3) {
      console.log('[ReliableUpdates] Poor WebSocket health, switching to hybrid mode');
      setConnectionStrategy('hybrid');
    }
  }, [wsConnected, lastWebSocketActivity, fallbackToPollingAfter, hasActiveJobs, connectionHealth.missedPongs]);

  // Set fallback timer when jobs are active
  useEffect(() => {
    if (hasActiveJobs && wsConnected && connectionStrategy === 'websocket') {
      // Set timer to fall back to polling if no WebSocket activity
      fallbackTimeoutRef.current = window.setTimeout(() => {
        console.log('[ReliableUpdates] Fallback timeout reached, switching to hybrid mode');
        setConnectionStrategy('hybrid');
      }, fallbackToPollingAfter);
      
      return () => {
        if (fallbackTimeoutRef.current) {
          window.clearTimeout(fallbackTimeoutRef.current);
        }
      };
    }
  }, [hasActiveJobs, wsConnected, connectionStrategy, fallbackToPollingAfter]);

  // Monitor connection health periodically
  useEffect(() => {
    const healthCheckInterval = setInterval(checkConnectionHealth, 5000);
    return () => clearInterval(healthCheckInterval);
  }, [checkConnectionHealth]);

  // Switch back to WebSocket when connection improves
  useEffect(() => {
    if (wsConnected && connectionHealth.missedPongs === 0 && connectionStrategy !== 'websocket') {
      // Give it a moment to stabilize
      const switchBackTimer = setTimeout(() => {
        if (wsConnected && connectionHealth.missedPongs === 0) {
          console.log('[ReliableUpdates] WebSocket connection stable, switching back to WebSocket mode');
          setConnectionStrategy('websocket');
          setLastWebSocketActivity(new Date());
        }
      }, 5000);
      
      return () => clearTimeout(switchBackTimer);
    }
  }, [wsConnected, connectionHealth.missedPongs, connectionStrategy]);

  // Update strategy ref for external access
  useEffect(() => {
    strategyRef.current = connectionStrategy;
  }, [connectionStrategy]);

  // Manual refresh function
  const refreshJobStatus = useCallback(async () => {
    console.log('[ReliableUpdates] Manual refresh requested');
    await fetchActiveJobs();
  }, [fetchActiveJobs]);

  // Force WebSocket reconnection
  const forceReconnect = useCallback(() => {
    console.log('[ReliableUpdates] Force reconnect requested');
    disconnectWebSocket();
    setTimeout(() => {
      reconnectWebSocket();
      setConnectionStrategy('websocket');
    }, 1000);
  }, [disconnectWebSocket, reconnectWebSocket]);

  // Add job to tracking (called when starting a new scraping job)
  const trackJob = useCallback((job: ScrapingJob) => {
    console.log('[ReliableUpdates] Tracking new job:', job);
    addJob(job);
    
    // Switch to WebSocket mode for real-time updates
    if (wsConnected) {
      setConnectionStrategy('websocket');
      setLastWebSocketActivity(new Date());
    }
    
    // Start session keepalive when tracking first job
    if (!isKeepaliveActive) {
      console.log('[ReliableUpdates] 🚀 Starting session keepalive for scraping job');
      startKeepalive();
    }
  }, [addJob, wsConnected, isKeepaliveActive, startKeepalive]);

  return {
    // Connection status
    isWebSocketConnected: wsConnected,
    connectionStrategy,
    connectionHealth,
    lastWebSocketActivity,
    
    // Job state
    activeJobs,
    hasActiveJobs,
    isLoading: jobsLoading,
    
    // Actions
    trackJob,
    refreshJobStatus,
    forceReconnect,
    updateJob,
    removeJob,
    
    // Computed status
    isReceivingUpdates: connectionStrategy === 'websocket' && wsConnected,
    isPollingFallback: connectionStrategy === 'polling' || connectionStrategy === 'hybrid',
    needsManualRefresh: !wsConnected && !hasActiveJobs,
    
    // Debug info
    debugInfo: {
      strategy: connectionStrategy,
      wsConnected,
      lastActivity: lastWebSocketActivity,
      healthStats: connectionHealth,
      activeJobCount: activeJobs.length
    }
  };
};

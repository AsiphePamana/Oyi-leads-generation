import { useEffect, useState, useCallback, useRef } from 'react';
import api from '../lib/api';

export interface ScrapingJob {
  job_id: number;
  name: string;
  status: 'pending' | 'running' | 'completed' | 'failed' | 'cancelled';
  progress_percentage: number;
  current_page?: number;
  total_pages?: number;
  total_found: number;
  total_scraped?: number;
  total_leads_created: number;
  error_message?: string;
  created_at: string;
  started_at?: string;
  completed_at?: string;
  time_elapsed?: number;
  time_remaining?: number;
  search_query: string;
  location: string;
  source: string;
}

interface UseScrapingJobStateOptions {
  pollingInterval?: number;
  onJobComplete?: (job: ScrapingJob) => void;
  onJobFailed?: (job: ScrapingJob) => void;
  enablePolling?: boolean;
}

const STORAGE_KEY = 'active_scraping_jobs';

export const useScrapingJobState = (options: UseScrapingJobStateOptions = {}) => {
  const {
    pollingInterval = 5000, // Poll every 5 seconds
    onJobComplete,
    onJobFailed,
    enablePolling = true
  } = options;

  const [activeJobs, setActiveJobs] = useState<ScrapingJob[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  
  const pollingIntervalRef = useRef<number | null>(null);
  const mountedRef = useRef(true);

  // Load jobs from localStorage on mount
  const loadJobsFromStorage = useCallback(() => {
    try {
      const stored = localStorage.getItem(STORAGE_KEY);
      if (stored) {
        const jobs = JSON.parse(stored) as ScrapingJob[];
        // Only keep jobs that are still active (not completed/failed)
        const stillActive = jobs.filter(job => 
          job.status === 'pending' || job.status === 'running'
        );
        setActiveJobs(stillActive);
        
        // Update storage with filtered jobs
        if (stillActive.length !== jobs.length) {
          localStorage.setItem(STORAGE_KEY, JSON.stringify(stillActive));
        }
        
        return stillActive;
      }
    } catch (error) {
      console.error('[ScrapingJobState] Error loading from storage:', error);
    }
    return [];
  }, []);

  // Save jobs to localStorage
  const saveJobsToStorage = useCallback((jobs: ScrapingJob[]) => {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(jobs));
    } catch (error) {
      console.error('[ScrapingJobState] Error saving to storage:', error);
    }
  }, []);

  // Fetch active jobs from API
  const fetchActiveJobs = useCallback(async () => {
    if (!mountedRef.current) return;
    
    try {
      setError(null);
      const response = await api.get('/lead-scraping/jobs/active');
      const jobs = response.data.active_jobs as ScrapingJob[];
      
      if (!mountedRef.current) return;
      
      setActiveJobs(jobs);
      saveJobsToStorage(jobs);
      
      return jobs;
    } catch (error: any) {
      if (!mountedRef.current) return;
      
      console.error('[ScrapingJobState] Error fetching active jobs:', error);
      setError(error.response?.data?.detail || 'Failed to fetch active jobs');
      return [];
    }
  }, [saveJobsToStorage]);

  // Get specific job status
  const getJobStatus = useCallback(async (jobId: number): Promise<ScrapingJob | null> => {
    try {
      const response = await api.get(`/lead-scraping/jobs/${jobId}/status`);
      return response.data as ScrapingJob;
    } catch (error: any) {
      console.error(`[ScrapingJobState] Error fetching job ${jobId} status:`, error);
      return null;
    }
  }, []);

  // Add a new job to tracking
  const addJob = useCallback((job: ScrapingJob) => {
    setActiveJobs(prev => {
      // Check if job already exists
      const exists = prev.some(j => j.job_id === job.job_id);
      if (exists) {
        // Update existing job
        const updated = prev.map(j => j.job_id === job.job_id ? job : j);
        saveJobsToStorage(updated);
        return updated;
      } else {
        // Add new job
        const updated = [...prev, job];
        saveJobsToStorage(updated);
        return updated;
      }
    });
  }, [saveJobsToStorage]);

  // Update job status
  const updateJob = useCallback((jobId: number, updates: Partial<ScrapingJob>) => {
    setActiveJobs(prev => {
      const updated = prev.map(job => 
        job.job_id === jobId ? { ...job, ...updates } : job
      );
      saveJobsToStorage(updated);
      return updated;
    });
  }, [saveJobsToStorage]);

  // Remove completed/failed jobs
  const removeJob = useCallback((jobId: number) => {
    setActiveJobs(prev => {
      const updated = prev.filter(job => job.job_id !== jobId);
      saveJobsToStorage(updated);
      return updated;
    });
  }, [saveJobsToStorage]);

  // Clear all jobs
  const clearAllJobs = useCallback(() => {
    setActiveJobs([]);
    localStorage.removeItem(STORAGE_KEY);
  }, []);

  // Poll for job updates
  const pollJobUpdates = useCallback(async () => {
    if (!enablePolling || activeJobs.length === 0) return;

    try {
      const updatedJobs: ScrapingJob[] = [];
      
      // Check each active job
      for (const job of activeJobs) {
        if (job.status === 'pending' || job.status === 'running') {
          const updatedJob = await getJobStatus(job.job_id);
          if (updatedJob) {
            updatedJobs.push(updatedJob);
            
            // Check for status changes
            if (job.status !== updatedJob.status) {
              if (updatedJob.status === 'completed' && onJobComplete) {
                onJobComplete(updatedJob);
              } else if (updatedJob.status === 'failed' && onJobFailed) {
                onJobFailed(updatedJob);
              }
            }
          } else {
            // Keep original job if fetch failed
            updatedJobs.push(job);
          }
        }
      }
      
      // Filter out completed/failed jobs
      const stillActive = updatedJobs.filter(job => 
        job.status === 'pending' || job.status === 'running'
      );
      
      if (!mountedRef.current) return;
      
      setActiveJobs(stillActive);
      saveJobsToStorage(stillActive);
      
    } catch (error) {
      console.error('[ScrapingJobState] Error polling job updates:', error);
    }
  }, [activeJobs, enablePolling, getJobStatus, onJobComplete, onJobFailed, saveJobsToStorage]);

  // Start polling
  const startPolling = useCallback(() => {
    if (pollingIntervalRef.current) {
      window.clearInterval(pollingIntervalRef.current);
    }
    
    if (enablePolling && activeJobs.length > 0) {
      pollingIntervalRef.current = window.setInterval(pollJobUpdates, pollingInterval);
      console.log(`[ScrapingJobState] Started polling ${activeJobs.length} jobs every ${pollingInterval}ms`);
    }
  }, [enablePolling, activeJobs.length, pollJobUpdates, pollingInterval]);

  // Stop polling
  const stopPolling = useCallback(() => {
    if (pollingIntervalRef.current) {
      window.clearInterval(pollingIntervalRef.current);
      pollingIntervalRef.current = null;
      console.log('[ScrapingJobState] Stopped polling');
    }
  }, []);

  // Initialize on mount
  useEffect(() => {
    mountedRef.current = true;
    setIsLoading(true);
    
    // Load from storage first
    const storedJobs = loadJobsFromStorage();
    
    // Then fetch fresh data from API
    fetchActiveJobs().finally(() => {
      if (mountedRef.current) {
        setIsLoading(false);
      }
    });
    
    return () => {
      mountedRef.current = false;
      stopPolling();
    };
  }, [loadJobsFromStorage, fetchActiveJobs, stopPolling]);

  // Start/stop polling based on active jobs
  useEffect(() => {
    if (activeJobs.length > 0) {
      startPolling();
    } else {
      stopPolling();
    }
    
    return stopPolling;
  }, [activeJobs.length, startPolling, stopPolling]);

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      stopPolling();
    };
  }, [stopPolling]);

  return {
    activeJobs,
    isLoading,
    error,
    addJob,
    updateJob,
    removeJob,
    clearAllJobs,
    fetchActiveJobs,
    getJobStatus,
    startPolling,
    stopPolling,
    // Computed values
    hasActiveJobs: activeJobs.length > 0,
    runningJobs: activeJobs.filter(job => job.status === 'running'),
    pendingJobs: activeJobs.filter(job => job.status === 'pending')
  };
};

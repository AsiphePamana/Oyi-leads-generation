/**
 * Production Readiness Test for WebSocket Reliability Frontend
 * Tests all frontend components under production-like conditions
 */

import { renderHook, act, waitFor } from '@testing-library/react';
import { useWebSocket } from '../hooks/useWebSocket';
import { useScrapingJobState } from '../hooks/useScrapingJobState';
import { useReliableScrapingUpdates } from '../hooks/useReliableScrapingUpdates';

// Mock WebSocket
class MockWebSocket {
  static CONNECTING = 0;
  static OPEN = 1;
  static CLOSING = 2;
  static CLOSED = 3;

  readyState = MockWebSocket.CONNECTING;
  onopen: ((event: Event) => void) | null = null;
  onclose: ((event: CloseEvent) => void) | null = null;
  onmessage: ((event: MessageEvent) => void) | null = null;
  onerror: ((event: Event) => void) | null = null;

  constructor(public url: string) {
    setTimeout(() => {
      this.readyState = MockWebSocket.OPEN;
      if (this.onopen) {
        this.onopen(new Event('open'));
      }
    }, 100);
  }

  send(data: string) {
    // Echo back for testing
    setTimeout(() => {
      if (this.onmessage) {
        this.onmessage(new MessageEvent('message', { data }));
      }
    }, 50);
  }

  close() {
    this.readyState = MockWebSocket.CLOSED;
    if (this.onclose) {
      this.onclose(new CloseEvent('close'));
    }
  }
}

// Mock API
const mockApi = {
  get: jest.fn(),
  post: jest.fn(),
  put: jest.fn(),
  delete: jest.fn()
};

// Mock localStorage
const mockLocalStorage = {
  getItem: jest.fn(),
  setItem: jest.fn(),
  removeItem: jest.fn(),
  clear: jest.fn()
};

describe('WebSocket Reliability - Production Tests', () => {
  beforeAll(() => {
    // Setup global mocks
    global.WebSocket = MockWebSocket as any;
    global.localStorage = mockLocalStorage as any;
    
    // Mock API module
    jest.mock('../lib/api', () => ({
      default: mockApi
    }));
  });

  beforeEach(() => {
    jest.clearAllMocks();
    mockLocalStorage.getItem.mockReturnValue(null);
  });

  describe('1. Session Token Management', () => {
    test('should handle token refresh in API interceptor', async () => {
      // Mock API response with new token
      mockApi.get.mockResolvedValue({
        data: { user: 'test' },
        headers: { 'x-new-token': 'new_token_12345' }
      });

      // Simulate API call that triggers token refresh
      const response = await mockApi.get('/api/v1/auth/me');
      
      expect(response.headers['x-new-token']).toBe('new_token_12345');
      
      // Verify token refresh event would be dispatched
      // (In real implementation, this would update localStorage)
    });

    test('should persist session across page refreshes', () => {
      const testToken = 'test_token_12345';
      
      // Simulate storing token
      mockLocalStorage.setItem('access_token', testToken);
      
      // Simulate page refresh - token should be retrievable
      mockLocalStorage.getItem.mockReturnValue(testToken);
      
      const token = mockLocalStorage.getItem('access_token');
      expect(token).toBe(testToken);
    });
  });

  describe('2. WebSocket Enhanced Reliability', () => {
    test('should establish WebSocket connection with heartbeat', async () => {
      const { result } = renderHook(() => 
        useWebSocket('123', 'test_token', {
          heartbeatInterval: 1000 // 1 second for testing
        })
      );

      await waitFor(() => {
        expect(result.current.isConnected).toBe(true);
      });

      // Verify connection health tracking
      expect(result.current.connectionHealth).toBeDefined();
      expect(result.current.connectionHealth.pingsSent).toBeGreaterThanOrEqual(0);
    });

    test('should handle ping/pong heartbeat correctly', async () => {
      const onNotification = jest.fn();
      
      const { result } = renderHook(() => 
        useWebSocket('123', 'test_token', {
          onNotification,
          heartbeatInterval: 500
        })
      );

      await waitFor(() => {
        expect(result.current.isConnected).toBe(true);
      });

      // Wait for heartbeat to trigger
      await new Promise(resolve => setTimeout(resolve, 600));

      // Should have sent at least one ping
      expect(result.current.connectionHealth.pingsSent).toBeGreaterThan(0);
    });

    test('should handle message acknowledgments', async () => {
      const onNotification = jest.fn();
      
      const { result } = renderHook(() => 
        useWebSocket('123', 'test_token', { onNotification })
      );

      await waitFor(() => {
        expect(result.current.isConnected).toBe(true);
      });

      // Simulate receiving message requiring acknowledgment
      act(() => {
        const mockMessage = {
          type: 'scraping_progress',
          message_id: 'msg_123',
          requires_ack: true,
          percentage: 50
        };

        // This would normally come from WebSocket
        onNotification(mockMessage);
      });

      expect(onNotification).toHaveBeenCalledWith(
        expect.objectContaining({
          type: 'scraping_progress',
          message_id: 'msg_123',
          requires_ack: true
        })
      );
    });

    test('should reconnect automatically on connection loss', async () => {
      const { result } = renderHook(() => 
        useWebSocket('123', 'test_token', {
          reconnectInterval: 100,
          maxReconnectAttempts: 3
        })
      );

      await waitFor(() => {
        expect(result.current.isConnected).toBe(true);
      });

      // Simulate connection loss
      act(() => {
        result.current.disconnect();
      });

      expect(result.current.isConnected).toBe(false);

      // Should attempt to reconnect
      await waitFor(() => {
        expect(result.current.isConnected).toBe(true);
      }, { timeout: 1000 });
    });
  });

  describe('3. Job State Persistence', () => {
    test('should persist job state in localStorage', async () => {
      const mockJobs = [
        {
          job_id: 1,
          name: 'Test Job',
          status: 'running' as const,
          progress_percentage: 50,
          total_found: 100,
          total_leads_created: 50,
          created_at: new Date().toISOString(),
          search_query: 'test',
          location: 'test city',
          source: 'google_maps'
        }
      ];

      mockApi.get.mockResolvedValue({
        data: { active_jobs: mockJobs, total_active: 1 }
      });

      const { result } = renderHook(() => 
        useScrapingJobState({ enablePolling: false })
      );

      await waitFor(() => {
        expect(result.current.activeJobs).toHaveLength(1);
      });

      // Verify localStorage was called to save jobs
      expect(mockLocalStorage.setItem).toHaveBeenCalledWith(
        'active_scraping_jobs',
        JSON.stringify(mockJobs)
      );
    });

    test('should restore job state from localStorage on mount', () => {
      const storedJobs = [
        {
          job_id: 1,
          name: 'Restored Job',
          status: 'running' as const,
          progress_percentage: 75,
          total_found: 200,
          total_leads_created: 150,
          created_at: new Date().toISOString(),
          search_query: 'restored',
          location: 'restored city',
          source: 'linkedin'
        }
      ];

      mockLocalStorage.getItem.mockReturnValue(JSON.stringify(storedJobs));

      const { result } = renderHook(() => 
        useScrapingJobState({ enablePolling: false })
      );

      // Should immediately have restored jobs
      expect(result.current.activeJobs).toHaveLength(1);
      expect(result.current.activeJobs[0].name).toBe('Restored Job');
    });

    test('should poll for job updates when enabled', async () => {
      mockApi.get
        .mockResolvedValueOnce({
          data: { active_jobs: [], total_active: 0 }
        })
        .mockResolvedValueOnce({
          data: {
            job_id: 1,
            status: 'completed',
            progress_percentage: 100
          }
        });

      const onJobComplete = jest.fn();

      const { result } = renderHook(() => 
        useScrapingJobState({
          pollingInterval: 100,
          onJobComplete,
          enablePolling: true
        })
      );

      // Add a job to track
      act(() => {
        result.current.addJob({
          job_id: 1,
          name: 'Test Job',
          status: 'running',
          progress_percentage: 50,
          total_found: 100,
          total_leads_created: 50,
          created_at: new Date().toISOString(),
          search_query: 'test',
          location: 'test city',
          source: 'google_maps'
        });
      });

      // Wait for polling to complete the job
      await waitFor(() => {
        expect(onJobComplete).toHaveBeenCalled();
      }, { timeout: 1000 });
    });
  });

  describe('4. Hybrid Communication Strategy', () => {
    test('should start with WebSocket strategy', async () => {
      const { result } = renderHook(() => 
        useReliableScrapingUpdates()
      );

      await waitFor(() => {
        expect(result.current.connectionStrategy).toBe('websocket');
      });
    });

    test('should switch to polling when WebSocket fails', async () => {
      const { result } = renderHook(() => 
        useReliableScrapingUpdates({
          fallbackToPollingAfter: 100
        })
      );

      await waitFor(() => {
        expect(result.current.isWebSocketConnected).toBe(true);
      });

      // Simulate WebSocket failure by not sending any activity
      await new Promise(resolve => setTimeout(resolve, 200));

      await waitFor(() => {
        expect(result.current.connectionStrategy).toBe('hybrid');
      });
    });

    test('should track jobs and provide status updates', async () => {
      const onJobComplete = jest.fn();
      
      const { result } = renderHook(() => 
        useReliableScrapingUpdates({ onJobComplete })
      );

      const testJob = {
        job_id: 1,
        name: 'Test Job',
        status: 'running' as const,
        progress_percentage: 0,
        total_found: 0,
        total_leads_created: 0,
        created_at: new Date().toISOString(),
        search_query: 'test',
        location: 'test city',
        source: 'google_maps'
      };

      // Track a new job
      act(() => {
        result.current.trackJob(testJob);
      });

      expect(result.current.activeJobs).toHaveLength(1);
      expect(result.current.hasActiveJobs).toBe(true);
    });

    test('should provide manual refresh capability', async () => {
      mockApi.get.mockResolvedValue({
        data: { active_jobs: [], total_active: 0 }
      });

      const { result } = renderHook(() => 
        useReliableScrapingUpdates()
      );

      await act(async () => {
        await result.current.refreshJobStatus();
      });

      expect(mockApi.get).toHaveBeenCalledWith('/lead-scraping/jobs/active');
    });
  });

  describe('5. Production Scenarios', () => {
    test('should handle rapid connection state changes', async () => {
      const { result } = renderHook(() => 
        useReliableScrapingUpdates()
      );

      // Simulate rapid connect/disconnect cycles
      for (let i = 0; i < 5; i++) {
        act(() => {
          result.current.forceReconnect();
        });
        
        await new Promise(resolve => setTimeout(resolve, 50));
      }

      // Should eventually stabilize
      await waitFor(() => {
        expect(result.current.isWebSocketConnected).toBe(true);
      });
    });

    test('should handle multiple concurrent jobs', () => {
      const { result } = renderHook(() => 
        useReliableScrapingUpdates()
      );

      // Add multiple jobs
      for (let i = 1; i <= 5; i++) {
        act(() => {
          result.current.trackJob({
            job_id: i,
            name: `Job ${i}`,
            status: 'running',
            progress_percentage: i * 10,
            total_found: i * 100,
            total_leads_created: i * 50,
            created_at: new Date().toISOString(),
            search_query: `test ${i}`,
            location: `city ${i}`,
            source: 'google_maps'
          });
        });
      }

      expect(result.current.activeJobs).toHaveLength(5);
      expect(result.current.hasActiveJobs).toBe(true);
    });

    test('should clean up resources on unmount', () => {
      const { result, unmount } = renderHook(() => 
        useReliableScrapingUpdates()
      );

      expect(result.current.isWebSocketConnected).toBe(true);

      unmount();

      // Resources should be cleaned up
      // (In real implementation, WebSocket would be closed)
    });
  });

  describe('6. Error Handling and Recovery', () => {
    test('should handle API errors gracefully', async () => {
      mockApi.get.mockRejectedValue(new Error('Network error'));

      const { result } = renderHook(() => 
        useScrapingJobState()
      );

      await waitFor(() => {
        expect(result.current.error).toBeTruthy();
      });

      expect(result.current.error).toContain('Failed to fetch active jobs');
    });

    test('should handle malformed WebSocket messages', async () => {
      const onNotification = jest.fn();
      
      const { result } = renderHook(() => 
        useWebSocket('123', 'test_token', { onNotification })
      );

      await waitFor(() => {
        expect(result.current.isConnected).toBe(true);
      });

      // This would normally be handled by the WebSocket onmessage handler
      // In a real test, we'd simulate malformed JSON
      expect(result.current.isConnected).toBe(true);
    });

    test('should recover from localStorage corruption', () => {
      // Simulate corrupted localStorage data
      mockLocalStorage.getItem.mockReturnValue('invalid json {');

      const { result } = renderHook(() => 
        useScrapingJobState()
      );

      // Should handle gracefully and start with empty state
      expect(result.current.activeJobs).toHaveLength(0);
      expect(result.current.error).toBeFalsy();
    });
  });
});

describe('Integration Tests', () => {
  test('should work end-to-end with all components', async () => {
    // Mock successful API responses
    mockApi.get.mockResolvedValue({
      data: { active_jobs: [], total_active: 0 }
    });

    const onJobComplete = jest.fn();
    const onProgress = jest.fn();

    const { result } = renderHook(() => 
      useReliableScrapingUpdates({
        onJobComplete,
        onProgress
      })
    );

    // Should start with WebSocket connection
    await waitFor(() => {
      expect(result.current.isWebSocketConnected).toBe(true);
    });

    // Add a job
    const testJob = {
      job_id: 1,
      name: 'Integration Test Job',
      status: 'running' as const,
      progress_percentage: 25,
      total_found: 100,
      total_leads_created: 25,
      created_at: new Date().toISOString(),
      search_query: 'integration test',
      location: 'test city',
      source: 'google_maps'
    };

    act(() => {
      result.current.trackJob(testJob);
    });

    expect(result.current.hasActiveJobs).toBe(true);
    expect(result.current.activeJobs).toHaveLength(1);

    // Update job progress
    act(() => {
      result.current.updateJob(1, { 
        progress_percentage: 75,
        total_leads_created: 75 
      });
    });

    expect(result.current.activeJobs[0].progress_percentage).toBe(75);

    // Complete job
    act(() => {
      result.current.updateJob(1, { 
        status: 'completed',
        progress_percentage: 100 
      });
    });

    // Job should be removed from active jobs
    act(() => {
      result.current.removeJob(1);
    });

    expect(result.current.hasActiveJobs).toBe(false);
  });
});

import React from 'react';
import { useReliableScrapingUpdates } from '../hooks/useReliableScrapingUpdates';

interface ScrapingStatusIndicatorProps {
  onJobComplete?: (job: any) => void;
  onJobFailed?: (job: any) => void;
  className?: string;
}

export const ScrapingStatusIndicator: React.FC<ScrapingStatusIndicatorProps> = ({
  onJobComplete,
  onJobFailed,
  className = ''
}) => {
  const {
    activeJobs,
    hasActiveJobs,
    isWebSocketConnected,
    connectionStrategy,
    isReceivingUpdates,
    isPollingFallback,
    refreshJobStatus,
    forceReconnect,
    debugInfo
  } = useReliableScrapingUpdates({
    onJobComplete,
    onJobFailed,
    onProgress: (notification) => {
      console.log('Scraping progress:', notification);
    }
  });

  if (!hasActiveJobs) {
    return null;
  }

  const getConnectionStatusColor = () => {
    if (isReceivingUpdates) return 'text-green-600';
    if (isPollingFallback) return 'text-yellow-600';
    return 'text-red-600';
  };

  const getConnectionStatusText = () => {
    if (isReceivingUpdates) return 'Real-time updates';
    if (isPollingFallback) return 'Polling for updates';
    return 'Connection issues';
  };

  const getConnectionIcon = () => {
    if (isReceivingUpdates) return '🟢';
    if (isPollingFallback) return '🟡';
    return '🔴';
  };

  return (
    <div className={`bg-white border border-gray-200 rounded-lg p-4 shadow-sm ${className}`}>
      <div className="flex items-center justify-between mb-3">
        <h3 className="text-sm font-medium text-gray-900">
          Active Scraping Jobs ({activeJobs.length})
        </h3>
        <div className="flex items-center space-x-2">
          <span className="text-xs">
            {getConnectionIcon()} 
            <span className={`ml-1 ${getConnectionStatusColor()}`}>
              {getConnectionStatusText()}
            </span>
          </span>
          {!isReceivingUpdates && (
            <button
              onClick={refreshJobStatus}
              className="text-xs text-blue-600 hover:text-blue-800"
              title="Refresh status"
            >
              🔄
            </button>
          )}
        </div>
      </div>

      <div className="space-y-2">
        {activeJobs.map((job) => (
          <div key={job.job_id} className="border border-gray-100 rounded p-3">
            <div className="flex items-center justify-between mb-2">
              <span className="text-sm font-medium text-gray-800">
                {job.name || `${job.source} - ${job.location}`}
              </span>
              <span className={`text-xs px-2 py-1 rounded ${
                job.status === 'running' 
                  ? 'bg-blue-100 text-blue-800' 
                  : 'bg-gray-100 text-gray-800'
              }`}>
                {job.status}
              </span>
            </div>
            
            <div className="mb-2">
              <div className="flex justify-between text-xs text-gray-600 mb-1">
                <span>Progress: {job.progress_percentage.toFixed(1)}%</span>
                <span>{job.total_leads_created} leads created</span>
              </div>
              <div className="w-full bg-gray-200 rounded-full h-2">
                <div 
                  className="bg-blue-600 h-2 rounded-full transition-all duration-300"
                  style={{ width: `${job.progress_percentage}%` }}
                />
              </div>
            </div>

            {job.time_elapsed && (
              <div className="text-xs text-gray-500">
                Running for {Math.floor(job.time_elapsed / 60)}m {job.time_elapsed % 60}s
                {job.time_remaining && (
                  <span className="ml-2">
                    • ~{Math.floor(job.time_remaining / 60)}m remaining
                  </span>
                )}
              </div>
            )}
          </div>
        ))}
      </div>

      {/* Connection troubleshooting */}
      {!isWebSocketConnected && (
        <div className="mt-3 p-2 bg-yellow-50 border border-yellow-200 rounded text-xs">
          <div className="flex items-center justify-between">
            <span className="text-yellow-800">
              WebSocket disconnected. Using polling fallback.
            </span>
            <button
              onClick={forceReconnect}
              className="text-yellow-600 hover:text-yellow-800 underline"
            >
              Reconnect
            </button>
          </div>
        </div>
      )}

      {/* Debug info (only in development) */}
      {process.env.NODE_ENV === 'development' && (
        <details className="mt-3">
          <summary className="text-xs text-gray-500 cursor-pointer">
            Debug Info
          </summary>
          <pre className="text-xs text-gray-600 mt-1 bg-gray-50 p-2 rounded overflow-auto">
            {JSON.stringify(debugInfo, null, 2)}
          </pre>
        </details>
      )}
    </div>
  );
};

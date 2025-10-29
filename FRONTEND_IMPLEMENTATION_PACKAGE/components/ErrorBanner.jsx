import React from 'react';

/**
 * Full-width error banner component
 * Displays at the top of the page, outside any cards/forms
 */
const ErrorBanner = ({ message, onClose, type = 'error' }) => {
  if (!message) return null;

  const colors = {
    error: 'bg-red-500',
    warning: 'bg-yellow-500',
    info: 'bg-blue-500'
  };

  return (
    <div className={`fixed top-0 left-0 right-0 ${colors[type]} text-white p-4 z-50 shadow-lg animate-slideDown`}>
      <div className="container mx-auto max-w-7xl flex justify-between items-center px-4">
        <div className="flex items-center space-x-3">
          {/* Icon */}
          <svg className="w-6 h-6 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
          
          {/* Message */}
          <span className="font-medium">{message}</span>
        </div>
        
        {/* Close Button */}
        {onClose && (
          <button 
            onClick={onClose}
            className="text-white hover:text-gray-200 transition-colors ml-4"
            aria-label="Close notification"
          >
            <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        )}
      </div>
    </div>
  );
};

export default ErrorBanner;

import React, { createContext, useContext, useCallback, ReactNode } from 'react';
import { useWebSocket, WebSocketNotification } from '../hooks/useWebSocket';
import { useToast } from '../hooks/useToast';
import { ToastContainer } from '../components/ui/Toast';

interface NotificationContextType {
  isConnected: boolean;
  lastNotification: WebSocketNotification | null;
  toasts: ReturnType<typeof useToast>['toasts'];
  showSuccess: (message: string) => void;
  showError: (message: string) => void;
  showInfo: (message: string) => void;
  showWarning: (message: string) => void;
}

const NotificationContext = createContext<NotificationContextType | undefined>(undefined);

export const useNotifications = () => {
  const context = useContext(NotificationContext);
  if (!context) {
    throw new Error('useNotifications must be used within NotificationProvider');
  }
  return context;
};

interface NotificationProviderProps {
  children: ReactNode;
  userId: string | number;
  token: string;
  onCampaignUpdate?: (notification: WebSocketNotification) => void;
}

export const NotificationProvider: React.FC<NotificationProviderProps> = ({
  children,
  userId,
  token,
  onCampaignUpdate
}) => {
  const toast = useToast();

  const handleNotification = useCallback((notification: WebSocketNotification) => {
    console.log('[NotificationContext] Received:', notification);

    // Handle different notification types
    switch (notification.type) {
      case 'campaign_started':
        toast.showSuccess(
          notification.message || `Campaign "${notification.campaign_name}" has started!`
        );
        break;

      case 'campaign_progress':
        // Don't show toast for every progress update (too noisy)
        // Just trigger the callback for UI updates
        if (onCampaignUpdate) {
          onCampaignUpdate(notification);
        }
        // Show toast at milestone percentages
        if (notification.percentage && [25, 50, 75].includes(Math.round(notification.percentage))) {
          toast.showInfo(
            `Campaign progress: ${Math.round(notification.percentage)}% complete`
          );
        }
        break;

      case 'campaign_completed':
        toast.showSuccess(
          notification.message || `Campaign "${notification.campaign_name}" has completed!`
        );
        if (onCampaignUpdate) {
          onCampaignUpdate(notification);
        }
        break;

      case 'campaign_paused':
        toast.showWarning(
          notification.message || `Campaign "${notification.campaign_name}" has been paused`
        );
        if (onCampaignUpdate) {
          onCampaignUpdate(notification);
        }
        break;

      case 'campaign_resumed':
        toast.showInfo(
          notification.message || `Campaign "${notification.campaign_name}" has been resumed`
        );
        if (onCampaignUpdate) {
          onCampaignUpdate(notification);
        }
        break;

      case 'campaign_error':
        toast.showError(
          notification.message || 'An error occurred with your campaign'
        );
        break;

      case 'connection_established':
        console.log('[NotificationContext] WebSocket connected');
        break;

      default:
        console.log('[NotificationContext] Unknown notification type:', notification.type);
        if (onCampaignUpdate) {
          onCampaignUpdate(notification);
        }
    }
  }, [toast, onCampaignUpdate]);

  const { isConnected, lastNotification } = useWebSocket(userId, token, {
    onNotification: handleNotification
  });

  const value: NotificationContextType = {
    isConnected,
    lastNotification,
    toasts: toast.toasts,
    showSuccess: toast.showSuccess,
    showError: toast.showError,
    showInfo: toast.showInfo,
    showWarning: toast.showWarning
  };

  return (
    <NotificationContext.Provider value={value}>
      {children}
      <ToastContainer 
        toasts={toast.toasts} 
        onRemove={toast.removeToast} 
      />
    </NotificationContext.Provider>
  );
};

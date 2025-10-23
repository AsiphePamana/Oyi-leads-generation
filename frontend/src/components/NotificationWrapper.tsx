import React, { ReactNode } from 'react';
import { NotificationProvider } from '../contexts/NotificationContext';
import { useAuth } from '../contexts/AuthContext';

interface NotificationWrapperProps {
  children: ReactNode;
}

/**
 * Wrapper that conditionally provides NotificationProvider
 * only when user is authenticated
 */
export const NotificationWrapper: React.FC<NotificationWrapperProps> = ({ children }) => {
  const { user } = useAuth();

  // Get token
  const token = localStorage.getItem('access_token') || localStorage.getItem('token') || '';

  // Only provide NotificationProvider if user is authenticated
  if (user && user.id && token) {
    return (
      <NotificationProvider
        userId={user.id}
        token={token}
        onCampaignUpdate={(notification) => {
          // Global campaign update handler
          console.log('[NotificationWrapper] Campaign update:', notification);
        }}
      >
        {children}
      </NotificationProvider>
    );
  }

  // If not authenticated, just render children without WebSocket
  return <>{children}</>;
};

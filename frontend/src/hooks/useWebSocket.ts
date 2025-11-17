import { useEffect, useState, useCallback, useRef } from 'react';

export interface WebSocketNotification {
  type: string;
  campaign_id?: number;
  campaign_name?: string;
  message?: string;
  sent?: number;
  total?: number;
  percentage?: number;
  timestamp?: string;
  message_id?: string;
  requires_ack?: boolean;
  [key: string]: any;
}

interface UseWebSocketOptions {
  onNotification?: (notification: WebSocketNotification) => void;
  reconnectInterval?: number;
  maxReconnectAttempts?: number;
  heartbeatInterval?: number;
}

export const useWebSocket = (
  userId: string | number,
  token: string,
  options: UseWebSocketOptions = {}
) => {
  const {
    onNotification,
    reconnectInterval = 3000,
    maxReconnectAttempts = 5,
    heartbeatInterval = 30000
  } = options;

  const [isConnected, setIsConnected] = useState(false);
  const [lastNotification, setLastNotification] = useState<WebSocketNotification | null>(null);
  const [connectionHealth, setConnectionHealth] = useState({
    pingsSent: 0,
    pongsReceived: 0,
    lastPong: null as Date | null,
    missedPongs: 0
  });
  
  const wsRef = useRef<WebSocket | null>(null);
  const reconnectAttemptsRef = useRef(0);
  const reconnectTimeoutRef = useRef<number | null>(null);
  const heartbeatIntervalRef = useRef<number | null>(null);
  const pendingAcksRef = useRef<Set<string>>(new Set());

  const connect = useCallback(() => {
    if (!userId || !token) {
      console.warn('WebSocket: Missing userId or token');
      return;
    }

    try {
      const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
      const host = window.location.hostname;
      // Use same port as current page for WebSocket in production
      const port = window.location.port || '8000';
      const wsUrl = `${protocol}//${host}:${port}/api/v1/ws/${userId}?token=${token}`;

      console.log('[WebSocket] Connecting to:', wsUrl);

      const ws = new WebSocket(wsUrl);

      ws.onopen = () => {
        console.log('[WebSocket] Connected');
        setIsConnected(true);
        reconnectAttemptsRef.current = 0;
        
        // Start heartbeat
        if (heartbeatIntervalRef.current) {
          window.clearInterval(heartbeatIntervalRef.current);
        }
        
        heartbeatIntervalRef.current = window.setInterval(() => {
          if (ws.readyState === WebSocket.OPEN) {
            // Send ping
            ws.send(JSON.stringify({ type: 'ping', timestamp: new Date().toISOString() }));
            
            setConnectionHealth(prev => ({
              ...prev,
              pingsSent: prev.pingsSent + 1,
              missedPongs: prev.missedPongs + 1
            }));
            
            console.log('[WebSocket] Ping sent');
          }
        }, heartbeatInterval);
      };

      ws.onmessage = (event) => {
        try {
          const data: WebSocketNotification = JSON.parse(event.data);
          console.log('[WebSocket] Message received:', data);
          
          // Handle different message types
          if (data.type === 'ping') {
            // Respond to server ping with pong
            ws.send(JSON.stringify({ type: 'pong', timestamp: new Date().toISOString() }));
            console.log('[WebSocket] Pong sent in response to ping');
            return;
          }
          
          if (data.type === 'pong') {
            // Server responded to our ping
            setConnectionHealth(prev => ({
              ...prev,
              pongsReceived: prev.pongsReceived + 1,
              lastPong: new Date(),
              missedPongs: Math.max(0, prev.missedPongs - 1)
            }));
            console.log('[WebSocket] Pong received from server');
            return;
          }
          
          // Handle acknowledgment requirement
          if (data.requires_ack && data.message_id) {
            // Send acknowledgment
            ws.send(JSON.stringify({
              type: 'ack',
              message_id: data.message_id,
              timestamp: new Date().toISOString()
            }));
            console.log('[WebSocket] Acknowledgment sent for message:', data.message_id);
          }
          
          setLastNotification(data);
          
          if (onNotification) {
            onNotification(data);
          }
        } catch (error) {
          console.error('[WebSocket] Error parsing message:', error);
        }
      };

      ws.onerror = (error) => {
        console.error('[WebSocket] Error:', error);
      };

      ws.onclose = () => {
        console.log('[WebSocket] Disconnected');
        setIsConnected(false);
        wsRef.current = null;

        // Attempt to reconnect
        if (reconnectAttemptsRef.current < maxReconnectAttempts) {
          reconnectAttemptsRef.current += 1;
          console.log(
            `[WebSocket] Reconnecting... (Attempt ${reconnectAttemptsRef.current}/${maxReconnectAttempts})`
          );
          
          reconnectTimeoutRef.current = window.setTimeout(() => {
            connect();
          }, reconnectInterval);
        } else {
          console.error('[WebSocket] Max reconnection attempts reached');
        }
      };

      wsRef.current = ws;
    } catch (error) {
      console.error('[WebSocket] Connection error:', error);
    }
  }, [userId, token, onNotification, reconnectInterval, maxReconnectAttempts]);

  const disconnect = useCallback(() => {
    if (reconnectTimeoutRef.current) {
      window.clearTimeout(reconnectTimeoutRef.current);
    }

    if (heartbeatIntervalRef.current) {
      window.clearInterval(heartbeatIntervalRef.current);
    }

    if (wsRef.current) {
      wsRef.current.close();
      wsRef.current = null;
    }

    setIsConnected(false);
    setConnectionHealth({
      pingsSent: 0,
      pongsReceived: 0,
      lastPong: null,
      missedPongs: 0
    });
  }, []);

  const sendMessage = useCallback((message: any) => {
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify(message));
    } else {
      console.warn('[WebSocket] Cannot send message - not connected');
    }
  }, []);

  useEffect(() => {
    connect();

    return () => {
      disconnect();
    };
  }, [connect, disconnect]);

  return {
    isConnected,
    lastNotification,
    connectionHealth,
    sendMessage,
    reconnect: connect,
    disconnect
  };
};

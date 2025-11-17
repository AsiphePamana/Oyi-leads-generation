"""
WebSocket Connection Manager
Manages WebSocket connections and broadcasts notifications
"""

from typing import Dict, List, Set, Optional
from fastapi import WebSocket
import logging
import json
from datetime import datetime, timedelta
import asyncio
import uuid

logger = logging.getLogger(__name__)


class ConnectionManager:
    """Manages WebSocket connections for real-time notifications"""
    
    def __init__(self):
        # Store active connections: {user_id: [websocket1, websocket2, ...]}
        self.active_connections: Dict[int, List[WebSocket]] = {}
        
        # Store connection metadata
        self.connection_metadata: Dict[WebSocket, Dict] = {}
        
        # Message acknowledgment tracking: {message_id: {user_id, timestamp, acknowledged}}
        self.pending_messages: Dict[str, Dict] = {}
        
        # Connection health tracking
        self.connection_health: Dict[WebSocket, Dict] = {}
        
        # Heartbeat interval (seconds)
        self.heartbeat_interval = 30
        
        # Message timeout (seconds)
        self.message_timeout = 60
        
        logger.info("WebSocket ConnectionManager initialized with reliability features")
    
    async def connect(self, websocket: WebSocket, user_id: int):
        """
        Accept and register a new WebSocket connection
        
        Args:
            websocket: WebSocket connection
            user_id: User ID
        """
        await websocket.accept()
        
        # Add to active connections
        if user_id not in self.active_connections:
            self.active_connections[user_id] = []
        
        self.active_connections[user_id].append(websocket)
        
        # Store metadata
        connection_id = str(uuid.uuid4())
        self.connection_metadata[websocket] = {
            "connection_id": connection_id,
            "user_id": user_id,
            "connected_at": datetime.utcnow(),
            "last_ping": datetime.utcnow(),
            "last_pong": datetime.utcnow()
        }
        
        # Initialize health tracking
        self.connection_health[websocket] = {
            "ping_count": 0,
            "pong_count": 0,
            "missed_pongs": 0,
            "last_activity": datetime.utcnow()
        }
        
        logger.info(f"WebSocket connected: user_id={user_id}, total_connections={len(self.active_connections[user_id])}")
        
        # Send connection confirmation
        await self.send_personal_message(
            {
                "type": "connection_established",
                "message": "Connected to notification server",
                "timestamp": datetime.utcnow().isoformat()
            },
            websocket
        )
    
    def disconnect(self, websocket: WebSocket):
        """
        Remove a WebSocket connection
        
        Args:
            websocket: WebSocket connection to remove
        """
        # Get user_id from metadata
        metadata = self.connection_metadata.get(websocket)
        if not metadata:
            return
        
        user_id = metadata["user_id"]
        
        # Remove from active connections
        if user_id in self.active_connections:
            if websocket in self.active_connections[user_id]:
                self.active_connections[user_id].remove(websocket)
            
            # Remove user entry if no more connections
            if not self.active_connections[user_id]:
                del self.active_connections[user_id]
        
        # Remove metadata
        if websocket in self.connection_metadata:
            del self.connection_metadata[websocket]
        
        # Remove health tracking
        if websocket in self.connection_health:
            del self.connection_health[websocket]
        
        logger.info(f"WebSocket disconnected: user_id={user_id}")
    
    async def send_personal_message(self, message: dict, websocket: WebSocket, require_ack: bool = False):
        """
        Send message to a specific WebSocket connection
        
        Args:
            message: Message dictionary
            websocket: Target WebSocket
            require_ack: Whether to require acknowledgment
        """
        try:
            # Add message ID for acknowledgment tracking
            if require_ack:
                message_id = str(uuid.uuid4())
                message["message_id"] = message_id
                message["requires_ack"] = True
                
                # Track pending message
                self.pending_messages[message_id] = {
                    "user_id": self.connection_metadata.get(websocket, {}).get("user_id"),
                    "timestamp": datetime.utcnow(),
                    "acknowledged": False,
                    "websocket": websocket
                }
            
            await websocket.send_json(message)
            
            # Update connection activity
            if websocket in self.connection_health:
                self.connection_health[websocket]["last_activity"] = datetime.utcnow()
                
        except Exception as e:
            logger.error(f"Error sending personal message: {e}")
            self.disconnect(websocket)
    
    async def send_to_user(self, message: dict, user_id: int):
        """
        Send message to all connections of a specific user
        
        Args:
            message: Message dictionary
            user_id: Target user ID
        """
        if user_id not in self.active_connections:
            logger.debug(f"No active connections for user_id={user_id}")
            return
        
        # Add timestamp if not present
        if "timestamp" not in message:
            message["timestamp"] = datetime.utcnow().isoformat()
        
        # Send to all user's connections
        disconnected = []
        for websocket in self.active_connections[user_id]:
            try:
                await websocket.send_json(message)
            except Exception as e:
                logger.error(f"Error sending to user {user_id}: {e}")
                disconnected.append(websocket)
        
        # Clean up disconnected websockets
        for ws in disconnected:
            self.disconnect(ws)
    
    async def broadcast(self, message: dict, exclude_user_id: int = None):
        """
        Broadcast message to all connected users
        
        Args:
            message: Message dictionary
            exclude_user_id: Optional user ID to exclude from broadcast
        """
        if "timestamp" not in message:
            message["timestamp"] = datetime.utcnow().isoformat()
        
        disconnected = []
        
        for user_id, connections in self.active_connections.items():
            if exclude_user_id and user_id == exclude_user_id:
                continue
            
            for websocket in connections:
                try:
                    await websocket.send_json(message)
                except Exception as e:
                    logger.error(f"Error broadcasting to user {user_id}: {e}")
                    disconnected.append(websocket)
        
        # Clean up disconnected websockets
        for ws in disconnected:
            self.disconnect(ws)
    
    async def send_notification(
        self,
        user_id: int,
        notification_type: str,
        title: str,
        message: str,
        data: dict = None,
        priority: str = "normal"
    ):
        """
        Send a formatted notification to a user
        
        Args:
            user_id: Target user ID
            notification_type: Type of notification (email_sent, response_received, etc.)
            title: Notification title
            message: Notification message
            data: Additional data
            priority: Priority level (low, normal, high, urgent)
        """
        notification = {
            "type": "notification",
            "notification_type": notification_type,
            "title": title,
            "message": message,
            "priority": priority,
            "data": data or {},
            "timestamp": datetime.utcnow().isoformat(),
            "read": False
        }
        
        await self.send_to_user(notification, user_id)
        
        logger.info(f"Notification sent: user_id={user_id}, type={notification_type}")
    
    def get_active_users(self) -> List[int]:
        """Get list of user IDs with active connections"""
        return list(self.active_connections.keys())
    
    def get_connection_count(self, user_id: int = None) -> int:
        """
        Get number of active connections
        
        Args:
            user_id: Optional user ID to get count for specific user
            
        Returns:
            Connection count
        """
        if user_id:
            return len(self.active_connections.get(user_id, []))
        
        return sum(len(conns) for conns in self.active_connections.values())
    
    def is_user_online(self, user_id: int) -> bool:
        """Check if user has any active connections"""
        return user_id in self.active_connections and len(self.active_connections[user_id]) > 0
    
    async def ping_all(self):
        """Send ping to all connections to keep them alive"""
        ping_message = {
            "type": "ping",
            "timestamp": datetime.utcnow().isoformat()
        }
        
        disconnected = []
        
        for user_id, connections in self.active_connections.items():
            for websocket in connections:
                try:
                    await websocket.send_json(ping_message)
                    # Update last ping time
                    if websocket in self.connection_metadata:
                        self.connection_metadata[websocket]["last_ping"] = datetime.utcnow()
                except Exception as e:
                    logger.error(f"Error pinging user {user_id}: {e}")
                    disconnected.append(websocket)
        
        # Clean up disconnected websockets
        for ws in disconnected:
            self.disconnect(ws)
    
    async def handle_message_acknowledgment(self, message_id: str, websocket: WebSocket):
        """
        Handle acknowledgment of a message
        
        Args:
            message_id: ID of the acknowledged message
            websocket: WebSocket that sent the acknowledgment
        """
        if message_id in self.pending_messages:
            self.pending_messages[message_id]["acknowledged"] = True
            logger.debug(f"Message {message_id} acknowledged")
        else:
            logger.warning(f"Received acknowledgment for unknown message: {message_id}")
    
    async def handle_pong(self, websocket: WebSocket):
        """
        Handle pong response from client
        
        Args:
            websocket: WebSocket that sent the pong
        """
        if websocket in self.connection_health:
            self.connection_health[websocket]["pong_count"] += 1
            self.connection_health[websocket]["missed_pongs"] = 0
            self.connection_health[websocket]["last_activity"] = datetime.utcnow()
            
        if websocket in self.connection_metadata:
            self.connection_metadata[websocket]["last_pong"] = datetime.utcnow()
            
        logger.debug(f"Pong received from user {self.connection_metadata.get(websocket, {}).get('user_id')}")
    
    async def cleanup_expired_messages(self):
        """Clean up expired pending messages"""
        now = datetime.utcnow()
        expired_messages = []
        
        for message_id, message_info in self.pending_messages.items():
            if (now - message_info["timestamp"]).total_seconds() > self.message_timeout:
                expired_messages.append(message_id)
        
        for message_id in expired_messages:
            logger.warning(f"Message {message_id} expired without acknowledgment")
            del self.pending_messages[message_id]
    
    async def check_connection_health(self):
        """Check health of all connections and disconnect unhealthy ones"""
        now = datetime.utcnow()
        unhealthy_connections = []
        
        for websocket, health in self.connection_health.items():
            # Check if connection has been inactive for too long
            inactive_time = (now - health["last_activity"]).total_seconds()
            
            # Check for missed pongs
            if health["missed_pongs"] >= 3:
                logger.warning(f"Connection has {health['missed_pongs']} missed pongs - marking as unhealthy")
                unhealthy_connections.append(websocket)
            elif inactive_time > 300:  # 5 minutes of inactivity
                logger.warning(f"Connection inactive for {inactive_time} seconds - marking as unhealthy")
                unhealthy_connections.append(websocket)
        
        # Disconnect unhealthy connections
        for websocket in unhealthy_connections:
            self.disconnect(websocket)

    def get_stats(self) -> dict:
        """Get connection statistics"""
        return {
            "total_users": len(self.active_connections),
            "total_connections": self.get_connection_count(),
            "active_users": self.get_active_users(),
            "connections_per_user": {
                user_id: len(conns) 
                for user_id, conns in self.active_connections.items()
            },
            "pending_messages": len(self.pending_messages),
            "health_stats": {
                "healthy_connections": len([h for h in self.connection_health.values() if h["missed_pongs"] < 3]),
                "total_tracked": len(self.connection_health)
            }
        }


# Global connection manager instance
manager = ConnectionManager()

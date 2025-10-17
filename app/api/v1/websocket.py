"""
WebSocket API for Real-time Notifications
"""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, Query
from typing import Optional
import logging
import asyncio
import json
import redis.asyncio as aioredis

from app.core.websocket_manager import manager
from app.core.security import get_current_user_ws
from app.core.config import settings
from app.models.user import User

router = APIRouter()
logger = logging.getLogger(__name__)


@router.websocket("/ws/{user_id}")
async def websocket_endpoint(
    websocket: WebSocket,
    user_id: int,
    token: Optional[str] = Query(None)
):
    """
    WebSocket endpoint for real-time notifications
    
    Args:
        websocket: WebSocket connection
        user_id: User ID
        token: Authentication token (query parameter)
    
    Usage:
        ws://localhost:8000/api/v1/ws/123?token=your_jwt_token
    """
    
    # Authenticate user
    try:
        # TODO: Implement token validation
        # For now, accept connection (add auth in production)
        if not token:
            logger.warning(f"WebSocket connection without token: user_id={user_id}")
            # await websocket.close(code=1008, reason="Authentication required")
            # return
        
        # Connect to WebSocket
        await manager.connect(websocket, user_id)
        
        # Create Redis subscriber for this user
        redis_sub = await aioredis.from_url(
            settings.REDIS_URL,
            decode_responses=True
        )
        
        pubsub = redis_sub.pubsub()
        channel = f"notifications:user:{user_id}"
        await pubsub.subscribe(channel)
        
        logger.info(f"Subscribed to Redis channel: {channel}")
        
        # Create tasks for receiving messages
        async def redis_listener():
            """Listen for messages from Redis pub/sub"""
            try:
                async for message in pubsub.listen():
                    if message["type"] == "message":
                        try:
                            notification = json.loads(message["data"])
                            await manager.send_to_user(notification, user_id)
                        except json.JSONDecodeError as e:
                            logger.error(f"Invalid JSON in Redis message: {e}")
            except Exception as e:
                logger.error(f"Error in Redis listener: {e}")
        
        async def websocket_receiver():
            """Receive messages from WebSocket client"""
            try:
                while True:
                    data = await websocket.receive_text()
                    
                    try:
                        message = json.loads(data)
                        message_type = message.get("type")
                        
                        # Handle different message types
                        if message_type == "pong":
                            # Client responded to ping
                            logger.debug(f"Received pong from user {user_id}")
                        
                        elif message_type == "mark_read":
                            # Mark notification as read
                            notification_id = message.get("notification_id")
                            logger.debug(f"Mark notification {notification_id} as read")
                            # TODO: Update notification in database
                        
                        elif message_type == "subscribe":
                            # Subscribe to additional channels
                            channels = message.get("channels", [])
                            logger.debug(f"Subscribe to channels: {channels}")
                            # TODO: Implement channel subscription
                        
                        else:
                            logger.warning(f"Unknown message type: {message_type}")
                    
                    except json.JSONDecodeError:
                        logger.error(f"Invalid JSON from client: {data}")
            
            except WebSocketDisconnect:
                logger.info(f"WebSocket disconnected: user_id={user_id}")
            except Exception as e:
                logger.error(f"Error in WebSocket receiver: {e}")
        
        # Run both listeners concurrently
        try:
            await asyncio.gather(
                redis_listener(),
                websocket_receiver()
            )
        except Exception as e:
            logger.error(f"Error in WebSocket handlers: {e}")
        finally:
            # Cleanup
            await pubsub.unsubscribe(channel)
            await pubsub.close()
            await redis_sub.close()
            manager.disconnect(websocket)
    
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        logger.info(f"WebSocket disconnected: user_id={user_id}")
    
    except Exception as e:
        logger.error(f"WebSocket error for user {user_id}: {e}")
        try:
            await websocket.close(code=1011, reason=str(e))
        except:
            pass
        manager.disconnect(websocket)


@router.get("/ws/stats")
async def get_websocket_stats():
    """Get WebSocket connection statistics"""
    return manager.get_stats()


@router.post("/ws/broadcast")
async def broadcast_message(
    message: dict,
    current_user: User = Depends(get_current_user_ws)
):
    """
    Broadcast message to all connected users (admin only)
    
    Args:
        message: Message to broadcast
        current_user: Current authenticated user
    """
    # Check if user is admin
    from app.models.user import UserRole
    
    if current_user.role not in [UserRole.SUPER_ADMIN, UserRole.ADMIN]:
        return {"error": "Unauthorized"}
    
    await manager.broadcast(message)
    
    return {
        "success": True,
        "message": "Broadcast sent",
        "recipients": manager.get_connection_count()
    }


@router.post("/ws/send/{user_id}")
async def send_to_user(
    user_id: int,
    message: dict,
    current_user: User = Depends(get_current_user_ws)
):
    """
    Send message to specific user (admin only)
    
    Args:
        user_id: Target user ID
        message: Message to send
        current_user: Current authenticated user
    """
    # Check if user is admin or sending to self
    from app.models.user import UserRole
    
    if current_user.role not in [UserRole.SUPER_ADMIN, UserRole.ADMIN] and current_user.id != user_id:
        return {"error": "Unauthorized"}
    
    await manager.send_to_user(message, user_id)
    
    return {
        "success": True,
        "message": "Message sent",
        "user_id": user_id,
        "online": manager.is_user_online(user_id)
    }


# Background task to ping connections
async def ping_connections():
    """Periodically ping all connections to keep them alive"""
    while True:
        await asyncio.sleep(30)  # Ping every 30 seconds
        try:
            await manager.ping_all()
        except Exception as e:
            logger.error(f"Error pinging connections: {e}")


# Start ping task on startup
@router.on_event("startup")
async def startup_event():
    """Start background tasks"""
    asyncio.create_task(ping_connections())
    logger.info("WebSocket ping task started")

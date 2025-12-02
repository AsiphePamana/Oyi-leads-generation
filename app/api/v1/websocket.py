"""
WebSocket API for Real-time Notifications
"""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, Query
from typing import Optional
import logging
import asyncio
import json
import redis.asyncio as aioredis

# Import with keepalive extension
from app.core.websocket_keepalive import manager
from app.core.security import verify_token, get_current_user
from app.core.config import settings
from app.core.database import get_db
from app.models.user import User
from sqlalchemy.orm import Session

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
        # Validate token if provided
        authenticated_user = None
        if token:
            logger.info(f"WebSocket connection WITH token: user_id={user_id}")
            
            # Verify JWT token
            email = verify_token(token)
            if not email:
                logger.warning(f"Invalid token for WebSocket connection: user_id={user_id}")
                await websocket.close(code=4001, reason="Invalid token")
                return
            
            # Get user from database to verify they exist and match user_id
            from app.core.database import SessionLocal
            db = SessionLocal()
            try:
                authenticated_user = db.query(User).filter(User.email == email).first()
                if not authenticated_user:
                    logger.warning(f"User not found for email {email}")
                    await websocket.close(code=4002, reason="User not found")
                    return
                
                # Verify user_id matches the authenticated user
                if authenticated_user.id != user_id:
                    logger.warning(f"User ID mismatch: token user {authenticated_user.id} != requested {user_id}")
                    await websocket.close(code=4003, reason="User ID mismatch")
                    return
                    
                logger.info(f"WebSocket authenticated successfully: {authenticated_user.email}")
            finally:
                db.close()
        else:
            logger.warning(f"WebSocket connection WITHOUT token: user_id={user_id}")
            # In production, you might want to reject connections without tokens
            # For now, we'll allow it but log a warning
        
        # Connect to WebSocket
        await manager.connect(websocket, user_id)
        
        # Send connection confirmation
        await websocket.send_json({
            "type": "connection_established",
            "message": "Connected to notification server",
            "user_id": user_id
        })
        
        logger.info(f"Connection established for user {user_id}, keeping alive with enhanced keepalive...")
        
        # TEMPORARY: Skip Redis for now to test basic WebSocket
        # Create Redis subscriber for this user
        # redis_sub = await aioredis.from_url(
        #     settings.REDIS_URL,
        #     decode_responses=True
        # )
        # 
        # pubsub = redis_sub.pubsub()
        # channel = f"notifications:user:{user_id}"
        # await pubsub.subscribe(channel)
        # 
        # logger.info(f"Subscribed to Redis channel: {channel}")
        
        # TEMPORARY: Comment out Redis listener
        # async def redis_listener():
        #     """Listen for messages from Redis pub/sub"""
        #     try:
        #         logger.info(f"Redis listener started for user {user_id}")
        #         async for message in pubsub.listen():
        #             if message["type"] == "message":
        #                 try:
        #                     notification = json.loads(message["data"])
        #                     await manager.send_to_user(notification, user_id)
        #                 except json.JSONDecodeError as e:
        #                     logger.error(f"Invalid JSON in Redis message: {e}")
        #         logger.warning(f"Redis listener exited for user {user_id}")
        #     except Exception as e:
        #         logger.error(f"Error in Redis listener for user {user_id}: {e}", exc_info=True)
        
        async def websocket_receiver():
            """Receive messages from WebSocket client"""
            try:
                logger.info(f"WebSocket receiver started for user {user_id}")
                while True:
                    data = await websocket.receive_text()
                    
                    try:
                        message = json.loads(data)
                        message_type = message.get("type")
                        
                        # Handle different message types
                        if message_type == "pong":
                            # Client responded to ping
                            await manager.handle_pong(websocket)
                            logger.debug(f"Received pong from user {user_id}")
                        
                        elif message_type == "ack":
                            # Message acknowledgment
                            message_id = message.get("message_id")
                            if message_id:
                                await manager.handle_message_acknowledgment(message_id, websocket)
                            else:
                                logger.warning("Received ack without message_id")
                        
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
                        
                        elif message_type == "token_refresh":
                            # Handle token refresh request
                            new_token = message.get("token")
                            if new_token:
                                # Verify the new token
                                email = verify_token(new_token)
                                if email and authenticated_user and authenticated_user.email == email:
                                    logger.info(f"WebSocket token refreshed for user {user_id}")
                                    # Send confirmation
                                    await websocket.send_json({
                                        "type": "token_refresh_ack",
                                        "status": "success",
                                        "message": "Token refreshed successfully"
                                    })
                                else:
                                    logger.warning(f"Invalid token refresh attempt for user {user_id}")
                                    await websocket.send_json({
                                        "type": "token_refresh_ack",
                                        "status": "error",
                                        "message": "Invalid token"
                                    })
                            else:
                                logger.warning(f"Token refresh without token for user {user_id}")
                        
                        else:
                            logger.warning(f"Unknown message type: {message_type}")
                    
                    except json.JSONDecodeError:
                        logger.error(f"Invalid JSON from client: {data}")
            
            except WebSocketDisconnect:
                logger.info(f"WebSocket receiver: client disconnected for user_id={user_id}")
            except Exception as e:
                logger.error(f"Error in WebSocket receiver for user {user_id}: {e}", exc_info=True)
        
        # TEMPORARY: Run only websocket_receiver (no Redis)
        try:
            logger.info(f"Starting WebSocket receiver for user {user_id}")
            await websocket_receiver()
            logger.warning(f"WebSocket receiver completed for user {user_id} - connection closing")
        except Exception as e:
            logger.error(f"Error in WebSocket handler for user {user_id}: {e}", exc_info=True)
        finally:
            # Cleanup
            # await pubsub.unsubscribe(channel)
            # await pubsub.close()
            # await redis_sub.close()
            manager.disconnect(websocket)
            logger.info(f"Cleanup completed for user {user_id}")
    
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
    current_user: User = Depends(get_current_user)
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
    current_user: User = Depends(get_current_user)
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

# Background task for health monitoring
async def health_monitor():
    """Monitor connection health and clean up expired messages"""
    while True:
        await asyncio.sleep(60)  # Check every minute
        try:
            await manager.check_connection_health()
            await manager.cleanup_expired_messages()
        except Exception as e:
            logger.error(f"Error in health monitor: {e}")

# Background tasks
_background_tasks = []

async def start_background_tasks():
    """Start all background tasks"""
    global _background_tasks
    
    # Start ping task
    ping_task = asyncio.create_task(ping_connections())
    _background_tasks.append(ping_task)
    
    # Start health monitor
    health_task = asyncio.create_task(health_monitor())
    _background_tasks.append(health_task)
    
    logger.info("WebSocket background tasks started")

async def stop_background_tasks():
    """Stop all background tasks"""
    global _background_tasks
    
    for task in _background_tasks:
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass
    
    _background_tasks.clear()
    logger.info("WebSocket background tasks stopped")

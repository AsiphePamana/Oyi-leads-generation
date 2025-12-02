"""
WebSocket Keepalive Extension
Adds keepalive functionality to websocket_manager.py
"""

import asyncio
import time
import logging
from fastapi import WebSocket
from app.core.websocket_manager import ConnectionManager

logger = logging.getLogger(__name__)

def extend_connection_manager(manager: ConnectionManager):
    """Extend the connection manager with keepalive functionality"""
    
    # Store the original connect and disconnect methods
    original_connect = manager.connect
    original_disconnect = manager.disconnect
    
    # Store keepalive tasks
    manager._keepalive_tasks = {}
    
    async def start_keepalive(websocket: WebSocket):
        """Start keepalive pings for a websocket connection"""
        # Cancel existing task if present
        if websocket in manager._keepalive_tasks:
            manager._keepalive_tasks[websocket].cancel()
            
        # Create new keepalive task
        manager._keepalive_tasks[websocket] = asyncio.create_task(
            _keepalive_loop(manager, websocket)
        )
        logger.debug(f"Started keepalive for websocket {id(websocket)}")
    
    async def stop_keepalive(websocket: WebSocket):
        """Stop keepalive pings for a websocket connection"""
        if websocket in manager._keepalive_tasks:
            manager._keepalive_tasks[websocket].cancel()
            del manager._keepalive_tasks[websocket]
            logger.debug(f"Stopped keepalive for websocket {id(websocket)}")
    
    async def _keepalive_loop(manager, websocket: WebSocket):
        """Send periodic keepalive pings"""
        try:
            while True:
                # Wait before sending keepalive
                await asyncio.sleep(30)
                
                # Check if connection still active
                metadata = manager.connection_metadata.get(websocket)
                if not metadata:
                    logger.debug("Keepalive: connection metadata not found, stopping")
                    break
                
                user_id = metadata.get("user_id")
                if not user_id:
                    logger.debug("Keepalive: user_id not found, stopping")
                    break
                
                # Check if this websocket is still in active connections
                is_active = False
                if user_id in manager.active_connections:
                    is_active = websocket in manager.active_connections[user_id]
                
                if not is_active:
                    logger.debug("Keepalive: websocket no longer active, stopping")
                    break
                
                # Send keepalive ping
                try:
                    await manager.send_personal_message(
                        {
                            "type": "keepalive",
                            "timestamp": time.time()
                        },
                        websocket
                    )
                    logger.debug(f"Sent keepalive ping to user {user_id}")
                except Exception as e:
                    logger.error(f"Error sending keepalive: {e}")
                    break
        except asyncio.CancelledError:
            # Task was cancelled, which is fine
            pass
        except Exception as e:
            logger.error(f"Error in keepalive loop: {e}")
    
    # Enhanced connect method
    async def enhanced_connect(websocket: WebSocket, user_id: int):
        """Enhanced connect method that starts keepalive"""
        await original_connect(websocket, user_id)
        await start_keepalive(websocket)
    
    # Enhanced disconnect method
    def enhanced_disconnect(websocket: WebSocket):
        """Enhanced disconnect method that stops keepalive"""
        # Stop keepalive
        asyncio.create_task(stop_keepalive(websocket))
        # Call original disconnect
        original_disconnect(websocket)
    
    # Replace methods
    manager.connect = enhanced_connect
    manager.disconnect = enhanced_disconnect
    manager.start_keepalive = start_keepalive
    manager.stop_keepalive = stop_keepalive
    
    return manager

# Automatically extend the connection manager when imported
from app.core.websocket_manager import manager
extend_connection_manager(manager)

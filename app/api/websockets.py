from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query, Depends
from typing import Dict, List
import json
import logging
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.redis_client import set_driver_location
from app.api.deps import get_user_from_token
from app.core.database import get_db
from app.models.user import UserRole

logger = logging.getLogger(__name__)
router = APIRouter()

class ConnectionManager:
    def __init__(self):
        # Maps driver_id to their active websocket
        self.active_drivers: Dict[int, WebSocket] = {}

    async def connect_driver(self, websocket: WebSocket, driver_id: int):
        await websocket.accept()
        self.active_drivers[driver_id] = websocket
        logger.info(f"Driver {driver_id} connected online")

    def disconnect_driver(self, driver_id: int):
        if driver_id in self.active_drivers:
            del self.active_drivers[driver_id]
            logger.info(f"Driver {driver_id} dropped connection")

manager = ConnectionManager()

@router.websocket("/driver")
async def driver_location_endpoint(
    websocket: WebSocket, 
    token: str = Query(...),
    db: AsyncSession = Depends(get_db)
):
    """ Secured: Driver must provide a valid JWT token to stream location. """
    user = await get_user_from_token(token, db)
    
    if not user or user.role != UserRole.DRIVER:
        await websocket.close(code=1008) # Policy Violation
        return

    driver_id = user.id
    await manager.connect_driver(websocket, driver_id)
    try:
        while True:
            # Reaping coordinates from the Driver's phone
            data = await websocket.receive_text()
            payload = json.loads(data)
            
            lat = payload.get("lat")
            lng = payload.get("lng")
            
            if lat and lng:
                await set_driver_location(driver_id, lat, lng)
                
    except WebSocketDisconnect:
        manager.disconnect_driver(driver_id)
    except Exception as e:
        logger.error(f"WebSocket error for driver {driver_id}: {e}")
        manager.disconnect_driver(driver_id)
        await websocket.close()

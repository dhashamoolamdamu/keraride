import redis.asyncio as redis
import json
import logging
from app.core.config import settings

logger = logging.getLogger(__name__)

# Initialize Redis from settings
redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True)

async def set_driver_location(driver_id: int, lat: float, lng: float):
    """
    Stores Driver GPS pings in Redis.
    Expires heavily to clean up memory (Fallback: Drivers who lose signal drop off radar).
    """
    try:
        # EX=60 means if a driver doesn't ping for 60 seconds, they are considered offline geologically
        await redis_client.set(f"driver_location:{driver_id}", json.dumps({"lat": lat, "lng": lng}), ex=60)
    except Exception as e:
        logger.error(f"Redis Location Update Failed: {e}")

async def get_driver_location(driver_id: int):
    try:
        data = await redis_client.get(f"driver_location:{driver_id}")
        return json.loads(data) if data else None
    except Exception as e:
        logger.error(f"Redis Read Failed: {e}")
        return None

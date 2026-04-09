from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.models.user import User, UserRole
import logging

logger = logging.getLogger(__name__)

class DriverService:
    @staticmethod
    async def find_best_driver(pickup_lat: float, pickup_lng: float, db: AsyncSession):
        """
        Matching Algorithm: Nearest + Rating + Availability.
        [Backend Execution fallback using PostgreSQL since PostGIS isn't mounted yet]
        Sorts active drivers by rating descending.
        """
        # In a full PostGIS setup, we would run ST_Distance here.
        # Fallback to fetching active drivers and sorting them purely by Rating
        logger.info("Executing algorithmic driver sweep...")
        
        stmt = select(User).where(
            User.role == UserRole.DRIVER,
            User.is_active == True,
            User.is_verified == True
        ).order_by(User.driver_rating.desc()).limit(5)
        
        result = await db.execute(stmt)
        available_drivers = result.scalars().all()
        
        if not available_drivers:
            # Edge Case explicitly handled in the service layer, preventing route crashes
            return None
            
        # The topmost driver is the one with the highest rating. 
        # (Redis mapping would filter by exact Haversine distance here)
        best_match = available_drivers[0]
        logger.info(f"Matched Rider with Driver ID {best_match.id} (Rating: {best_match.driver_rating})")
        return best_match

driver_service = DriverService()

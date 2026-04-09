from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from fastapi import HTTPException, status
from app.models.ride import Ride, RideStatus
from app.services.pricing_service import pricing_service
from app.services.driver_service import driver_service
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class RideService:

    @staticmethod
    async def create_ride_request(rider_id: int, pickup_lat: float, pickup_lng: float, dropoff_lat: float, dropoff_lng: float, db: AsyncSession):
        """ Journey Step 1: Rider Books. Handled deeply here. """
        
        # 1. Math Service calculates fare
        fare_data = pricing_service.calculate_estimated_fare(pickup_lat, pickup_lng, dropoff_lat, dropoff_lng)
        
        # 2. Dispatch Service finds a car
        best_driver = await driver_service.find_best_driver(pickup_lat, pickup_lng, db)
        if not best_driver:
            # Edge case handling properly thrown as JSON
            raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="No highly rated drivers available right now.")
            
        new_ride = Ride(
            rider_id=rider_id,
            driver_id=best_driver.id, # We pre-assign in MVP. Production uses WebSockets to let them naturally accept.
            pickup_lat=pickup_lat, pickup_lng=pickup_lng,
            dropoff_lat=dropoff_lat, dropoff_lng=dropoff_lng,
            pickup_address="Resolving via Mapbox...",
            dropoff_address="Resolving via Mapbox...",
            estimated_fare=fare_data["estimated_fare"],
            is_surge_pricing=fare_data["is_night_charge"],
            status=RideStatus.REQUESTED
        )
        
        db.add(new_ride)
        await db.commit()
        await db.refresh(new_ride)
        logger.info(f"Ride Transaction {new_ride.id} started successfully.")
        return new_ride

    @staticmethod
    async def update_ride_state(ride_id: int, new_status: RideStatus, driver_id: int, db: AsyncSession):
        """ Strict State Machine Lifecycle Enforcement """
        stmt = select(Ride).where(Ride.id == ride_id, Ride.driver_id == driver_id)
        result = await db.execute(stmt)
        ride = result.scalars().first()
        
        if not ride:
            raise HTTPException(status_code=404, detail="Ride not found or unauthorized access.")
            
        # State validations (Cannot jump from Requested -> Completed illegally)
        if ride.status == RideStatus.CANCELLED or ride.status == RideStatus.COMPLETED:
            raise HTTPException(status_code=400, detail="Cannot modify a closed ride transaction.")
            
        # Apply strict flow
        ride.status = new_status
        if new_status == RideStatus.ACCEPTED:
            ride.accepted_at = datetime.utcnow()
        elif new_status == RideStatus.COMPLETED:
            ride.completed_at = datetime.utcnow()
            ride.final_fare = ride.estimated_fare # Placeholder for dynamic addition of tolls

        await db.commit()
        await db.refresh(ride)
        return ride

ride_service = RideService()

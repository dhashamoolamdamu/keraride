from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List
from app.core.database import get_db
from app.models.ride import Ride, RideStatus
from app.models.user import User, UserRole
from app.schemas.ride import RideCreate, RideOut
from app.api.deps import get_current_user, RoleChecker

router = APIRouter()

@router.post("/request", response_model=RideOut, status_code=status.HTTP_201_CREATED)
async def request_ride(
    ride_in: RideCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)):
    
    """ Create a new ride request. Only Riders can request. """
    if current_user.role != UserRole.RIDER:
        raise HTTPException(status_code=403, detail="Only riders can request rides")

    # Placeholder pricing logic (Usually calls a separate service or DB function)
    estimated_fare = 150.0 

    new_ride = Ride(
        rider_id=current_user.id,
        pickup_lat=ride_in.pickup_lat, 
        pickup_lng=ride_in.pickup_lng,
        dropoff_lat=ride_in.dropoff_lat, 
        dropoff_lng=ride_in.dropoff_lng,
        pickup_address=ride_in.pickup_address, 
        dropoff_address=ride_in.dropoff_address,
        estimated_fare=estimated_fare,
        status=RideStatus.REQUESTED
    )
    
    db.add(new_ride)
    try:
        await db.commit()
        await db.refresh(new_ride)
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail="Failed to create ride request")
    
    # TODO: Trigger Redis PubSub for nearby drivers
    
    return new_ride

@router.get("/history", response_model=List[RideOut])
async def get_ride_history(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)):
    
    """ Get ride history for the current user (Rider or Driver) """
    if current_user.role == UserRole.RIDER:
        stmt = select(Ride).where(Ride.rider_id == current_user.id).order_by(Ride.requested_at.desc())
    else:
        stmt = select(Ride).where(Ride.driver_id == current_user.id).order_by(Ride.requested_at.desc())
        
    result = await db.execute(stmt)
    return result.scalars().all()

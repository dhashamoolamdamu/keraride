from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from app.models.ride import RideStatus, RideMood

class RideCreate(BaseModel):
    pickup_lat: float
    pickup_lng: float
    dropoff_lat: float
    dropoff_lng: float
    pickup_address: str
    dropoff_address: str
    mood_preference: Optional[RideMood] = RideMood.CHILL
    language_preference: Optional[str] = "english"

class RideOut(BaseModel):
    id: int
    rider_id: int
    driver_id: Optional[int]
    pickup_lat: float
    pickup_lng: float
    dropoff_lat: float
    dropoff_lng: float
    pickup_address: str
    dropoff_address: str
    status: RideStatus
    estimated_fare: float
    final_fare: Optional[float]
    requested_at: datetime
    accepted_at: Optional[datetime]
    completed_at: Optional[datetime]

    class Config:
        from_attributes = True

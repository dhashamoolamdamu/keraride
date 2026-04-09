from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Enum, Boolean
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base
import enum

class RideStatus(enum.Enum):
    REQUESTED = "requested"
    ACCEPTED = "accepted"
    ARRIVED = "arrived"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class RideMood(enum.Enum):
    CHILL = "chill"
    ENERGETIC = "energetic"
    ZEN = "zen"
    SILENT = "silent"
    CINEMATIC = "cinematic"

class Ride(Base):
    __tablename__ = "rides"

    id = Column(Integer, primary_key=True, index=True)
    rider_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    driver_id = Column(Integer, ForeignKey("users.id"), nullable=True) # Null until accepted
    
    # Locations stored as WKT (Well-Known Text) or simple lat/lng coords for start
    pickup_lat = Column(Float, nullable=False)
    pickup_lng = Column(Float, nullable=False)
    dropoff_lat = Column(Float, nullable=False)
    dropoff_lng = Column(Float, nullable=False)
    
    pickup_address = Column(String, nullable=False)
    dropoff_address = Column(String, nullable=False)
    
    # State & Pricing
    status = Column(Enum(RideStatus), default=RideStatus.REQUESTED, nullable=False)
    estimated_fare = Column(Float, nullable=False)
    final_fare = Column(Float, nullable=True) # Set upon completion
    is_surge_pricing = Column(Boolean, default=False)
    
    # Innovation extras
    mood_preference = Column(Enum(RideMood), default=RideMood.CHILL)
    language_preference = Column(String, nullable=True) # e.g. "malayalam"
    voice_command_id = Column(String, nullable=True) # Reference to voice log
    
    # Timestamps
    requested_at = Column(DateTime(timezone=True), server_default=func.now())
    accepted_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    rider = relationship("User", foreign_keys=[rider_id])
    driver = relationship("User", foreign_keys=[driver_id])

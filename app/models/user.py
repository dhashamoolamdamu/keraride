from sqlalchemy import Column, Integer, String, Boolean, DateTime, Float, Enum
from sqlalchemy.sql import func
from app.core.database import Base
import enum

class UserRole(enum.Enum):
    RIDER = "rider"
    DRIVER = "driver"
    ADMIN = "admin"

class Language(enum.Enum):
    MALAYALAM = "malayalam"
    ENGLISH = "english"
    HINDI = "hindi"
    TAMIL = "tamil"

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String, index=True, nullable=False)
    phone_number = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=True)
    hashed_password = Column(String, nullable=False)
    
    role = Column(Enum(UserRole), default=UserRole.RIDER, nullable=False)
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False) # Fallback: unverified users get restricted access
    
    # Innovation Features
    languages = Column(String, default="english") # Comma-separated or JSON list
    is_night_safety_active = Column(Boolean, default=False)
    
    # Driver Specific Fields (Nullable for riders)
    vehicle_type = Column(String, nullable=True) # e.g., 'mini', 'sedan', 'suv'
    vehicle_number = Column(String, nullable=True)
    driver_rating = Column(Float, default=5.0)
    
    # Automatic timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

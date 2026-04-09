from pydantic import BaseModel, EmailStr, Field
from app.models.user import UserRole
from typing import Optional

class UserCreate(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=50, description="Full Name is required")
    phone_number: str = Field(..., pattern=r'^\+?[1-9]\d{1,14}$', description="Valid E.164 phone number required")
    password: str = Field(..., min_length=8, description="Password must be at least 8 characters")
    role: UserRole = UserRole.RIDER
    email: Optional[EmailStr] = None
    
    # Innovation Features
    languages: Optional[str] = "english"
    
    # Driver Specific fallbacks
    vehicle_type: Optional[str] = None
    vehicle_number: Optional[str] = None

class UserOut(BaseModel):
    id: int
    full_name: str
    phone_number: str
    role: UserRole
    is_verified: bool
    languages: str
    is_night_safety_active: bool

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

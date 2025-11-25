# schemas/user.py
from pydantic import BaseModel, EmailStr, Field,field_validator,computed_field
from typing import Optional
from app.routers.user.validators import validate_email_format
from app.db.schemas.location_schemas import LocationOut
from app.db.schemas.membership_schemas import MembershipOut
from datetime import date


# --- Request Models ---
class UserCreate(BaseModel):
    first_name: str = Field(..., min_length=2, max_length=50)
    last_name: str = Field(..., min_length=2, max_length=50)
    gender: Optional[str] = None
    dob: Optional[date] = None  # Accepting as string to handle multiple formats
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None
    zip_code: Optional[str] = None
    email: EmailStr
    phone: Optional[str] = None
    image_url: Optional[str] = None  # 👈 add this    about: Optional[str] = None
    password: str = Field(..., min_length=6) # Will be hashed before saving
    memberships_id: int
    locations_id: int

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class OTPVerifyRequest(BaseModel):
    email: EmailStr
    otp: str

# --- Response Models ---
class UserResponse(BaseModel):
    id: int
    first_name: str
    last_name: str
    gender: Optional[str] = None
    dob: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None
    zip_code: Optional[str] = None
    email: EmailStr
    phone: Optional[str] = None
    about: Optional[str] = None
    user_status: Optional[str] = None
    bank_verified: Optional[bool] = False
    location: Optional[LocationOut] = None
    membership: Optional[MembershipOut] = None
    image_url: Optional[str] = None  # 👈 add this
    @computed_field
    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    status_code: int
    message: str
    access_token: str
    token_type: str = "bearer"
    user: UserResponse # Nested user details

class MessageResponse(BaseModel):
    message: str

class ForgotPasswordRequest(BaseModel):
    email: EmailStr

    @field_validator("email")
    def validate_email(cls, value):
        return validate_email_format(value)
    
    class Config:
        from_attributes = True


class CustomUserResponse(BaseModel):
    status_code: int
    message: str
    user: UserResponse

class OtpResponse(BaseModel):
    status_code: int
    message: str

class ResetPassword(BaseModel):
    status_code: int
    message: str

class ResetPasswordRequest(BaseModel):
    email: EmailStr
    otp: str
    password: str = Field(..., min_length=6) # Will be hashed before saving


class UserUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    gender: Optional[str] = None
    dob: Optional[str] = None
    about: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None
    zip_code: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    user_status: Optional[str] = None
    image_url: Optional[str] = None  # 👈 add this
    location: Optional[LocationOut] = None
    membership: Optional[MembershipOut] = None

    class Config:
        from_attributes = True

class LocationSchema(BaseModel):
    id: int
    name: str
    address: str
    city: str
    state: str
    country: str
    zip_code: str

    class Config:
        from_attributes = True


class MembershipSchema(BaseModel):
    id: int
    name: str
    description: str
    price: float

    class Config:
        from_attributes = True



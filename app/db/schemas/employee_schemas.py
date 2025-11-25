# schemas.py
from pydantic import BaseModel
from typing import List, Optional
from datetime import date, time

class EmployeeServiceCreate(BaseModel):
    service_id: int
    charges: Optional[float] = None

class EmployeeScheduleCreate(BaseModel):
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    day_of_week: Optional[str] = None
    start_time: time
    end_time: time
    shift_type: Optional[str] = None
    is_recurring: bool = False

class EmployeeBase(BaseModel):
    first_name: str
    last_name: str
    gender: Optional[str] = None
    dob: Optional[date] = None
    email: str
    phone: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None
    zip_code: Optional[str] = None
    memberships_id: Optional[int] = None
    locations_id: Optional[int] = None
    password_hash: str
    about: Optional[str] = None
    image_url: Optional[str] = None

class EmployeeCreate(EmployeeBase):
    services: List[EmployeeServiceCreate] = []
    schedules: List[EmployeeScheduleCreate] = []

class EmployeeUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    gender: Optional[str] = None
    dob: Optional[date] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None
    zip_code: Optional[str] = None
    memberships_id: Optional[int] = None
    locations_id: Optional[int] = None
    is_verified: Optional[bool] = None
    about: Optional[str] = None
    image_url: Optional[str] = None

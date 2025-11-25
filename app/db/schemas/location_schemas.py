# schemas.py

from pydantic import BaseModel
from typing import Optional

class LocationCreate(BaseModel):
    name: str
    short_name: str
    address: str
    city: str
    state: str
    country: str
    zip_code: str
    email: Optional[str] = None
    latitude: str
    longitude: str
    

class LocationOut(LocationCreate):
    id: int
    name: str
    
    class Config:
        from_attributes = True

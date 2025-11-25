from pydantic import BaseModel
from datetime import time

class LocationTimeBase(BaseModel):
    location_id: int
    day_of_week: str
    start_time: time
    end_time: time
    is_available: bool = True
    is_holiday: bool = False

class LocationTimeCreate(LocationTimeBase):
    pass

class LocationTimeUpdate(LocationTimeBase):
    pass

class LocationTimeOut(LocationTimeBase):
    id: int

    class Config:
        from_attributes = True

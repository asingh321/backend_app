from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class BookingCreate(BaseModel):
    user_id: int
    slot_id: int
    location_id: int
    service_id: int
    guest_id: Optional[int] = None
    room_id: Optional[int] = None
    employee_id: Optional[int] = None 
    slot_employee_ids: Optional[List[int]] = []
    
class BookingUpdateStatus(BaseModel):
    status: str  # booked / cancelled / completed
    is_present: Optional[bool] = None


class BookingResponse(BaseModel):
    id: int
    user_id: int
    slot_id: int
    service_id: int
    location_id: int
    guest_id: Optional[int]
    room_id: Optional[int]
    employee_id: Optional[int]  # 👈 added this
    status: str
    is_present: bool

    class Config:
        from_attributes = True


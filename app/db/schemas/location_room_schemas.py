from pydantic import BaseModel
from typing import Optional, List


class RoomBase(BaseModel):
    name: str
    location_id: int


class RoomCreate(RoomBase):
    pass


class RoomUpdate(BaseModel):
    name: Optional[str] = None
    location_id: Optional[int] = None


class RoomOut(RoomBase):
    id: int

    class Config:
        from_attributes = True


class RoomAssignService(BaseModel):
    room_id: int
    service_id: int


class RoomUnassignService(BaseModel):
    room_id: int
    service_id: int
